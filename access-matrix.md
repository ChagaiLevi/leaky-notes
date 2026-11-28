# Access Control Matrix — leaky-notes

## Test details

|                |                                                                               |
| -------------- | ----------------------------------------------------------------------------- |
| Date           | 25/11/2026                                                                    |
| Code version   | e6aa02d                                                                       |
| Environment    | WSL, `http://127.0.0.1:3001`                                                  |
| Starting state | Seeded data/leaky-notes.db with dummy users, products, and comments.          |
| Identities     | anonymous (no cookie) · alice (`alice.jar`, id = 2) · bob (`bob.jar`, id = 3) |

## 1. Route list (from `server.js`)

| #   | Method | Path           | What the route does (one sentence)                                                              |
| --- | ------ | -------------- | ----------------------------------------------------------------------------------------------- |
| 1   | POST   | /api/login     | Authenticates username and password                                                             |
| 2   | GET    | /api/users/:id | Checks whether the session is valid, and then grants access to the stored personal information. |
| 3   | GET    | /api/me/       | Checks whether you are logged into an account via the session in a cookie.                      |
| 4   | GET    | /api/logout    | Signing out of the account you are logged into                                                  |
| 5   | GET    | /api/products  | Fetches the products                                                                            |
| 6   | GET    | /api/comments  | Fetches the comments                                                                            |
| 7   | POST   | /api/comments  | Creates a new comment                                                                           |

## 2. "Should" — fill in before running anything

> In each cell: ✓ allowed / ✗ denied, plus the status code that should come back. Example: `✗ 401`.
> For a route that takes an ID: duplicate the row three times — the identity's **own** ID, **another user's** ID, and an ID that **does not exist** (e.g. 99).

| #   | Request                               | anonymous | alice | bob   |
| --- | ------------------------------------- | --------- | ----- | ----- |
| 1A  | POST /api/login                       | ✗ 401     | ✗ 401 | ✗ 401 |
| 1B  | POST /api/login + Alice's identifier  | ✓ 200     | ✓ 200 | ✗ 401 |
| 1C  | POST /api/login + Bob's identifier    | ✓ 200     | ✗ 401 | ✓ 200 |
| 2A  | GET /api/users/99                     | ✗ 404     | ✗ 404 | ✗404  |
| 2B  | GET /api/users/2 + Alice's identifier | ✗ 404     | ✓ 200 | ✗ 403 |
| 2C  | GET /api/users/3 + Bob's identifier   | ✗ 404     | ✗ 403 | ✓ 200 |
| 3   | GET /api/me/                          | ✗ 401     | ✓ 200 | ✓ 200 |
| 4   | GET /api/logout                       | ✓ 200     | ✓ 200 | ✓ 200 |
| 5   | GET /api/products                     | ✓ 200     | ✓ 200 | ✓ 200 |
| 6   | GET /api/comments                     | ✓ 200     | ✓ 200 | ✓ 200 |
| 7   | POST /api/comments                    | ✓ 200     | ✓ 200 | ✓ 200 |

## 3. "Is" — after running

> In each cell: the status code you actually got, plus a short note on the body. Mark ⚠️ on every cell that differs from table 2.
> Last column: what the server terminal printed during the request (or "nothing").

| #   | Request         | anonymous | alice | bob   | Server logged? |
| --- | --------------- | --------- | ----- | ----- | -------------- |
| 1A  | POST /api/login | ✗ 401     | ✗ 401 | ✗ 401 |                |
| 2   |                 |           |       |       |                |
| 3   |                 |           |       |       |                |
| 4   |                 |           |       |       |                |
| 5   |                 |           |       |       |                |
| 6   |                 |           |       |       |                |
| 7   |                 |           |       |       |                |

## 4. Gaps

> One entry per ⚠️ in table 3. Copy the block for each gap.

### Gap AM-01 — short title

**Exact request:**

```bash

```

|                                   |                                                              |
| --------------------------------- | ------------------------------------------------------------ |
| Identity                          |                                                              |
| Expected                          |                                                              |
| Got                               |                                                              |
| Question that broke               | identification / authentication / authorization / accounting |
| Why that one (one sentence)       |                                                              |
| What an attacker learns or can do |                                                              |
| Proven / estimated                |                                                              |

### Gap AM-02 — short title

**Exact request:**

```bash

```

|                                   |                                                              |
| --------------------------------- | ------------------------------------------------------------ |
| Identity                          |                                                              |
| Expected                          |                                                              |
| Got                               |                                                              |
| Question that broke               | identification / authentication / authorization / accounting |
| Why that one (one sentence)       |                                                              |
| What an attacker learns or can do |                                                              |
| Proven / estimated                |                                                              |

## 5. Optional — one fix

|                                                          |                                                     |
| -------------------------------------------------------- | --------------------------------------------------- |
| Which gap                                                |                                                     |
| What I changed (file and line)                           |                                                     |
| Code version after the fix                               |                                                     |
| Re-test: the exact same requests, and what came back now |                                                     |
| Status                                                   | Fixed (my claim) / Verified (re-ran, with evidence) |