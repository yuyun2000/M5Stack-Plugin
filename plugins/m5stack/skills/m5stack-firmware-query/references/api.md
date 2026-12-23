# M5Burner Public Query API

This reference describes the read-only routes used by the bundled CLI. The production catalog is dynamic, so do not copy current counts, rankings, versions, or download totals into long-lived documentation.

## Base URL

The default base URL is:

```text
https://burner.m5stack.com
```

Set `M5BURNER_API_BASE_URL` or pass `--base-url` to use a compatible deployment. For a compatible deployment, the CLI uses the original GET routes under `/api/v1`. The default website requires the public browser interface for most queries. The helper opens a fresh Playwright context, loads the requested pages, and reads only matching same-origin public catalog responses. The site initializes its own anonymous session. No browser profile, credential, or signed request is copied. The CLI keeps page data in memory for a single invocation.

The website and compatible APIs have different coverage. The browser adapts page sizes and checks totals, identifiers and requested filters. It supports one scope at a time for categories, public version history, and up to ten entries for each chart. UIFlow2 uses browser navigation to its public JSON endpoint, which does not require a request signature. No production command falls back to Python HTTP. For compatible deployments only, `recommended` uses `GET /api/v1/firmwares/recommended` with `limit` and `comments` uses `GET /api/v1/firmwares/{firmwareId}/comments` with `pageNum` and `pageSize`. The public CLI offers 13 supported commands and uses 12 distinct business API paths; derived intent search and device suggestions reuse the list and detail routes, while ranking selects between two routes.

## Supported Routes

| CLI mode | Method and route | Main parameters |
| --- | --- | --- |
| `search` | `GET /api/v1/firmwares` | `keyword`, `categoryId`, `deviceId`, `sort`, `pageNum`, `pageSize` |
| `intent-search` | aggregate of `GET /api/v1/firmwares` and public detail routes | `intent`, optional `keyword`, `categoryId`, `deviceId`, `sort`, pagination |
| `detail` | `GET /api/v1/firmwares/{firmwareId}` | `firmwareId` |
| `versions` | `GET /api/v1/firmwares/{firmwareId}/versions` | `firmwareId`, `scope` |
| `devices` | `GET /api/v1/devices` | `developerId` |
| `device-by-slug` | `GET /api/v1/devices/by-slug/{slug}` | `slug` |
| `categories` | `GET /api/v1/firmware-categories` | `language` header, `deviceId`, `developerUserId` |
| `developers` | `GET /api/v1/developers` | `keyword`, `pageNum`, `pageSize` |
| `developer` | `GET /api/v1/developers/{developerId}` | `developerId` |
| `developer-firmwares` | `GET /api/v1/developers/{developerId}/firmwares` | `developerId`, `keyword`, `categoryId`, `deviceId`, `pageNum`, `pageSize` |
| `uiflow2` | `GET /api/v1/firmwares/uiflow2/latest` | none |
| `ranking --kind weekly` | `GET /api/v1/firmwares/rankings/weekly` | `limit` |
| `ranking --kind all-time` | `GET /api/v1/firmwares/rankings/all-time` | `limit` |
| `recommend-device` | aggregate of public GET routes | `deviceId` or `deviceName`, `limit`, `sampleSize`, `detailLimit` |

The API also exposes a legacy UIFlow2 route, `/api/v1/firmwares/uiflow2/firmware`. It is intentionally not used by the CLI because the current `/latest` route provides direct CDN URLs.

Some deployments may leave `deviceSlug` empty or protect `/api/v1/devices/by-slug/{slug}` despite the documented public route. Prefer `devices` plus a `deviceId` for portable lookups; use `device-by-slug` only when the target deployment exposes it.

Verified production sort values for `GET /api/v1/firmwares` are `LATEST`, `MOST_DOWNLOADED`, and `MOST_LIKED`. Invalid guessed values such as `DOWNLOADS` or `MOST_COMMENTED` may return HTTP/API `400`.

Backend ranking limits are 50 for weekly rankings and 20 for all-time rankings; the website currently displays at most 10 per chart. For user-facing recommendation questions, use `recommend-device`, which combines catalog search, popularity, likes, and detail metadata for the requested device.

## Response Shapes

Most responses use an envelope such as:

```json
{
  "code": 200,
  "msg": "查询成功",
  "data": [],
  "requestId": "..."
}
```

Paginated routes commonly return `rows` and `total` instead of a list in `data`:

```json
{
  "code": 200,
  "msg": "查询成功",
  "rows": [],
  "total": 0,
  "requestId": "..."
}
```

Useful public fields include:

- Firmware cards/details: `firmwareId`, `firmwareName`, `sourceType`, `currentVersion`, `supportedDevices`, `categories`, and `statistics`. Use `detail` to reliably fetch `sourceUrl` and fuller descriptions; list cards may omit them.
- Versions: `versionId`, `versionName`, `publishTime`, `visibility`, `status`, `binFileName`, `downloadCount`, and `current`.
- Devices: `deviceId`, `deviceCode`, `deviceName`, `deviceSlug`, `productUrl`, and `firmwareCount`.
- Categories: `categoryId`, `categoryCode`, `categoryName`, and `firmwareCount`.
- UIFlow2: `firmwareName`, `versionName`, `deviceType`, and `downloadUrl`.
- Rankings: `rank`, `firmwareName`, `developerName`, and either `weeklyScore` or `totalScore`.

`firmwareDescription` and `currentVersion.versionDescription` are sometimes plain text and sometimes JSON strings shaped like `{"format":"markdown","content":"..."}`. The CLI unwraps these fields for recommendation scoring, but JSON output preserves the original API payload for normal query modes.

`intent-search --intent ai` returns a derived result rather than the raw API envelope. It includes `candidateTotal`, `categoryCandidateTotal`, `matchedTotal`, `results`, `excludedTotal`, a bounded `notableExclusions` sample, and `warnings`. The AI classifier requires functional signals in the firmware name or description; a category label or a note such as “made with ChatGPT/Claude” alone is not sufficient.

An HTTP `200` response with `code: 200` and an empty list is a valid no-result response. HTTP `401` or `403`, or an error envelope with a non-success `code`, must be reported as an access/error condition rather than converted to an empty result.

## Scope Boundary

Use anonymous access for this skill. A public page may be available even when its standalone API requires authentication. Account, developer-editing, upload, review, admin, notification, follow/like, and private-share routes are outside this skill. Do not work around authentication or use a token supplied in chat.
