"""Read the anonymous M5Burner pages in a fresh browser context.

Only consume catalog data returned by the website for normal page navigation.
No user profile, credentials, request signing, downloads or account actions.
"""

from __future__ import annotations

import re
from contextlib import ExitStack
from urllib.parse import parse_qs, urlencode, urlsplit

ORIGIN = "https://burner.m5stack.com"
SORT = {"LATEST": "", "MOST_DOWNLOADED": "downloads", "MOST_LIKED": "likes"}


class CatalogError(RuntimeError):
    def __init__(self, message, status=None, payload=None):
        super().__init__(message)
        self.status = status
        self.payload = payload


def matches(url, path, expected):
    parts = urlsplit(url)
    if (
        parts.scheme != "https"
        or parts.netloc != "burner.m5stack.com"
        or parts.path != path
    ):
        return False
    actual = parse_qs(parts.query)
    keys = {
        "deviceId",
        "categoryId",
        "developerId",
        "developerUserId",
        "keyword",
        "pageNum",
        "sort",
    }
    return all(
        actual.get(k, []) == ([str(expected[k])] if k in expected else []) for k in keys
    )


def slice_pages(fetch, page, limit):
    """Translate CLI offsets to the website's actual page size."""
    first, size = fetch(1)
    total = first.get("total")
    if not isinstance(total, int) or not isinstance(size, int) or size <= 0:
        raise CatalogError("Missing catalog total or page size")
    start = (page - 1) * limit
    end = min(start + limit, total)
    rows = []
    if not isinstance(first.get("rows"), list) or len(first["rows"]) != min(
        total, size
    ):
        raise CatalogError("Invalid first page of catalog data")
    for index in range(start // size + 1, (end + size - 1) // size + 1):
        payload, width = (first, size) if index == 1 else fetch(index)
        items = payload.get("rows")
        base = (index - 1) * size
        if (
            width != size
            or payload.get("total") != total
            or not isinstance(items, list)
            or len(items) != min(size, total - base)
        ):
            raise CatalogError(
                "Catalog changed or returned an incomplete page. Retry the query."
            )
        rows.extend(items[max(0, start - base) : end - base])
    identifiers = [row.get("firmwareId", row.get("developerId")) for row in rows]
    if None in identifiers or len(set(identifiers)) != len(rows):
        raise CatalogError("Missing or duplicate catalog identifiers. Retry the query.")
    return {**first, "rows": rows, "total": total}


class PublicCatalog:
    def __init__(self, timeout):
        self.timeout = timeout * 1000
        self.stack = ExitStack()
        self.pages = {}
        self.page = None
        self.language = None

    def close(self):
        self.stack.close()

    def start(self):
        try:
            from playwright.sync_api import Error, sync_playwright
        except ImportError:
            raise CatalogError(
                "Install Playwright with python3 -m pip install playwright, then run python3 -m playwright install chromium or use installed Chrome."
            ) from None
        pw = self.stack.enter_context(sync_playwright())
        try:
            browser = pw.chromium.launch(timeout=self.timeout)
        except Error:
            try:
                browser = pw.chromium.launch(channel="chrome", timeout=self.timeout)
            except Error:
                raise CatalogError(
                    "Unable to start a browser. Check browser permissions and install "
                    "matching Chromium with python3 -m playwright install chromium."
                ) from None
        self.stack.callback(browser.close)
        page = browser.new_page(accept_downloads=False, service_workers="block")
        page.set_default_timeout(self.timeout)
        # The site initializes its own anonymous session on page load.
        page.route(
            "**/*",
            lambda route: (
                route.continue_()
                if (
                    route.request.url.startswith(ORIGIN + "/")
                    and (
                        route.request.method in ("GET", "HEAD")
                        or (
                            route.request.method == "POST"
                            and urlsplit(route.request.url).path
                            == "/api/v1/auth/request-security/session"
                        )
                    )
                    and route.request.resource_type not in ("image", "media", "font")
                )
                else route.abort()
            ),
        )
        self.page = page

    def read(self, path, expected, action, skip_initial=False, navigate=False):
        def wanted(r):
            return (
                r.request.method == "GET"
                and matches(r.url, path, expected)
                and not (
                    skip_initial
                    and parse_qs(urlsplit(r.url).query).get("pageSize") == ["50"]
                )
            )

        # A previous page may still be loading the same catalog. Start a
        # fresh document before registering the listener for a new visit.
        if navigate:
            self.page.goto("about:blank")
        with self.page.expect_response(wanted) as event:
            action()
        response = event.value
        try:
            payload = response.json()
        except Exception as exc:
            raise CatalogError(
                f"Public catalog returned non-JSON data (HTTP {response.status})",
                response.status,
            ) from exc
        if not isinstance(payload, dict) or str(payload.get("code")) not in (
            "0",
            "200",
        ) or not response.ok:
            message = None
            if isinstance(payload, dict):
                message = payload.get("msg") or payload.get("message")
            raise CatalogError(
                message or "The public page returned an invalid catalog response",
                response.status, payload,
            )
        if not isinstance(payload.get("rows", payload.get("data")), (dict, list)):
            raise CatalogError("Missing catalog data")
        size = int(parse_qs(urlsplit(response.url).query).get("pageSize", ["0"])[0])
        return payload, size

    def visit(self, url):
        self.page.goto(ORIGIN + url, wait_until="domcontentloaded")

    def set_language(self, language):
        if language == self.language:
            return
        labels = {"US": "English", "CN": "中文", "JP": "日本語"}
        self.read(
            "/api/v1/firmware-categories", {}, lambda: self.visit("/"), navigate=True
        )
        actual = (
            self.page.locator("button:visible")
            .filter(has_text=re.compile(r"^(中文|English|日本語)$"))
            .first
        )
        current = actual.inner_text().strip()
        if current == labels[language]:
            self.language = language
            return
        actual.click()
        self.read(
            "/api/v1/firmware-categories",
            {},
            lambda: self.page.get_by_text(labels[language], exact=True).first.click(),
        )
        self.language = language

    def search(self, path, filters, index):
        key = (path, tuple(sorted(filters.items())), index)
        if key not in self.pages:
            sort = filters.get("sort", "LATEST")
            query = {
                "device": filters.get("deviceId"),
                "category": filters.get("categoryId"),
                "keyword": filters.get("keyword"),
                "sort": SORT[sort],
                "page": index,
            }
            url = "/firmwares?" + urlencode({k: v for k, v in query.items() if v})
            expected = dict(filters, sort=sort, pageNum=index)
            self.pages[key] = self.read(
                path, expected, lambda: self.visit(url), navigate=True
            )
        return self.pages[key]

    def authors(self, path, filters, page, size):
        def fetch(index):
            expected = dict(filters, pageNum=index)
            if index == 1:
                initial = self.read(
                    path, {"pageNum": 1}, lambda: self.visit("/authors"), navigate=True
                )
                if "keyword" in filters:
                    box = self.page.get_by_placeholder("Search authors")
                    box.fill(filters["keyword"])
                    return self.read(path, expected, lambda box=box: box.press("Enter"))
                return initial
            for i in range(2, index + 1):
                if i not in seen:
                    panel = (
                        self.page.locator(".overflow-x-auto")
                        .filter(has=self.page.locator("button"))
                        .first
                    )
                    seen[i] = self.read(
                        path,
                        dict(filters, pageNum=i),
                        lambda panel=panel: panel.evaluate(
                            "el => el.scrollLeft = el.scrollWidth"
                        ),
                    )
            return seen[index]

        seen = {}
        return slice_pages(fetch, page, size)

    def developer_list(self, path, filters, page, size):
        developer = path.split("/")[4]

        def fetch(index):
            expected = {"pageNum": 1, "sort": "LATEST"}
            if index == 1:
                value = self.read(
                    path,
                    expected,
                    lambda: self.visit("/developers/" + developer),
                    skip_initial=True,
                    navigate=True,
                )
                for key, option in filters.items():
                    if key == "keyword":
                        box = self.page.get_by_placeholder(
                            "Search firmware or keywords"
                        )
                        box.fill(option)
                        action = lambda box=box: box.press("Enter")
                    else:
                        resource, label = (
                            ("devices", "deviceName")
                            if key == "deviceId"
                            else ("firmware-categories", "categoryName")
                        )
                        entries = lookup[resource]
                        name = next(
                            (
                                x[label]
                                for x in entries
                                if str(x.get(key)) == str(option)
                            ),
                            None,
                        )
                        if not name:
                            raise CatalogError("Unknown developer catalog filter")
                        action = lambda name=name: self.page.get_by_role(
                            "button", name=name, exact=True
                        ).first.click()
                    expected[key] = option
                    value = self.read(path, expected, action)
                return value
            box = self.page.locator('input[type="text"]:visible').last
            box.fill(str(index))
            return self.read(
                path,
                dict(expected, **filters, pageNum=index),
                lambda box=box: box.press("Enter"),
            )

        lookup = {}
        for key, resource in (
            ("deviceId", "devices"),
            ("categoryId", "firmware-categories"),
        ):
            if filters.get(key):
                lookup[resource] = self.read(
                    "/api/v1/" + resource, {}, lambda: self.visit("/"), navigate=True
                )[0]["data"]
        return slice_pages(fetch, page, size)

    def get(self, path, params, language):
        filters = dict(params)
        page = filters.pop("pageNum", 1)
        size = filters.pop("pageSize", 20)
        if self.page is None:
            self.start()
        if path == "/api/v1/firmwares/uiflow2/latest":
            # This documented public endpoint accepts an unsigned browser navigation.
            return self.read(path, {}, lambda: self.visit(path), navigate=True)[0]
        if path.startswith(
            (
                "/api/v1/firmware-categories",
                "/api/v1/developers",
                "/api/v1/firmwares/rankings/",
            )
        ):
            self.set_language(language)
        if path == "/api/v1/firmwares":
            return slice_pages(lambda n: self.search(path, filters, n), page, size)
        if path == "/api/v1/developers":
            return self.authors(path, filters, page, size)
        if re.fullmatch(r"/api/v1/developers/[\w-]+/firmwares", path):
            return self.developer_list(path, filters, page, size)
        if path.startswith("/api/v1/firmwares/rankings/"):
            key = (path, language)
            if key not in self.pages:
                self.pages[key] = self.read(
                    path,
                    {},
                    lambda: (
                        self.visit("/"),
                        self.page.get_by_text("Trending", exact=True).first.click(),
                    ),
                    navigate=True,
                )[0]
            payload = self.pages[key]
            rows = payload["data"]
            if filters["limit"] > len(rows):
                raise CatalogError(
                    f"The public page shows at most {len(rows)} ranks. Reduce --limit."
                )
            return {**payload, "data": rows[: filters["limit"]]}
        if path in ("/api/v1/devices", "/api/v1/firmware-categories"):
            if "deviceId" in filters and "developerUserId" in filters:
                raise CatalogError(
                    "The public page supports one category scope at a time."
                )
            developer = filters.get("developerUserId") or filters.get("developerId")
            url = "/"
            if developer:
                if not re.fullmatch(r"[\w-]+", str(developer)):
                    raise CatalogError("Invalid developer identifier")
                url = "/developers/" + str(developer)
            if "deviceId" in filters:
                devices = self.get("/api/v1/devices", {}, language)["data"]
                slug = next(
                    (
                        d["deviceSlug"]
                        for d in devices
                        if str(d["deviceId"]) == str(filters["deviceId"])
                    ),
                    None,
                )
                if not slug or not re.fullmatch(r"[\w-]+", slug):
                    raise CatalogError("No public page for this device")
                url = "/device/" + slug
            return self.read(path, filters, lambda: self.visit(url), navigate=True)[0]
        match = re.fullmatch(
            r"/api/v1/(firmwares|developers|devices/by-slug)/([\w-]+)(/versions)?", path
        )
        if not match or filters.get("scope", "PUBLIC") != "PUBLIC":
            raise CatalogError("This query requires a compatible read-only API.")
        route = {
            "firmwares": "firmware",
            "developers": "developers",
            "devices/by-slug": "device",
        }[match[1]]
        return self.read(
            path, {}, lambda: self.visit(f"/{route}/{match[2]}"), navigate=True
        )[0]
