# Access Control Matrix — leaky-notes

## Test details

|                |                                                                               |
| -------------- | ----------------------------------------------------------------------------- |
| Date           | 28/11/2026 - 30/11/2026                                                       |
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

| #   | Request                                              | anonymous | alice                  | bob                  |
| --- | ---------------------------------------------------- | --------- | ---------------------- | -------------------- |
| 1A  | POST /api/login (No Details)                         | ✗ 401     | -----                  | -----                |
| 1B  | POST /api/login + alice + correct password           | ✓ 200     | -----                  | -----                |
| 1C  | POST /api/login + alice + wrong password             | ✗ 401     | -----                  | -----                |
| 1D  | POST /api/login + User does not exist                | ✗ 401     | -----                  | -----                |
| 2A  | GET /api/users/99                                    | ✗ 401     | ✗ 404                  | ✗ 404                |
| 2B  | GET /api/users/2                                     | ✗ 401     | ✓ 200                  | ✗ 404                |
| 2C  | GET /api/users/3                                     | ✗ 401     | ✗ 404                  | ✓ 200                |
| 3   | GET /api/me/                                         | ✗ 401     | ✓ 200                  | ✓ 200                |
| 4A  | GET /api/logout                                      | ✓ 200     | ✓ 200                  | ✓ 200                |
| 4B  | GET /api/me/ (with alice's old cookie, after logout) | -----     | ✗ 401                  | -----                |
| 5   | GET /api/products                                    | ✓ 200     | ✓ 200                  | ✓ 200                |
| 6   | GET /api/comments                                    | ✓ 200     | ✓ 200                  | ✓ 200                |
| 7   | POST /api/comments                                   | ✗ 401     | ✓ 200 · saved as alice | ✓ 200 · saved as bob |

## 3. "Is" — after running

> In each cell: the status code you actually got, plus a short note on the body. Mark ⚠️ on every cell that differs from table 2.
> Last column: what the server terminal printed during the request (or "nothing").

| #   | Request                                              | anonymous                                                   | alice                                                                  | bob                                                                  | Server logged? |
| --- | ---------------------------------------------------- | ----------------------------------------------------------- | ---------------------------------------------------------------------- | -------------------------------------------------------------------- | -------------- |
| 1A  | POST /api/login (No Details)                         | ✗ 401 · 0B · 0.005091s                                      | -----                                                                  | -----                                                                | Nothing        |
| 1B  | POST /api/login + alice + correct password           | ✓ 200 · 35B · 0.011752s · Profile of ID 2                   | -----                                                                  | -----                                                                | Nothing        |
| 1C  | POST /api/login + alice + wrong password             | ✗ 401 · 0B · 0.0047788s                                     | -----                                                                  | -----                                                                | Nothing        |
| 1D  | POST /api/login + User does not exist                | ✗ 401 · 0B · 0.0037792s                                     | -----                                                                  | -----                                                                | Nothing        |
| 2A  | GET /api/users/99                                    | ⚠️ ✗ 404 · 0B · 0.002165s                                    | ✗ 404 · 0B · 0.002667s                                                 | ✗ 404 · 0B · 0.001834s                                               | Nothing        |
| 2B  | GET /api/users/2                                     | ⚠️ ✗ 404 · 0B · 0.009927s                                    | ✓ 200 · 91B · 0.005773s · Profile of ID 2                              | ⚠️ ✗ 403 · 0B · 0.003578s                                             | Nothing        |
| 2C  | GET /api/users/3                                     | ⚠️ ✗ 404 · 0B · 0.003337s                                    | ⚠️ ✗ 403 · 0B · 0.003231s                                               | ✓ 200 · 87B · 0.003577s · Profile of ID 3                            | Nothing        |
| 3   | GET /api/me/                                         | ✗ 401 · 0B · 0.007728s                                      | ✓ 200 · 36B · 0.004305s · Profile of ID 2                              | ✓ 200 · 34B · 0.005632s · Profile of ID 3                            | Nothing        |
| 4A  | GET /api/logout                                      | ✓ 200 · 37B · 0.004878s                                     | ✓ 200 · 37B · 0.012126s                                                | ✓ 200 · 37B · 0.012399s                                              | Nothing        |
| 4B  | GET /api/me/ (with alice's old cookie, after logout) | -----                                                       | ✗ 401 · 0B · 0.001899s                                                 | -----                                                                | Nothing        |
| 5   | GET /api/products                                    | ✓ 200 · 433B · 0.003574s                                    | ✓ 200 · 433B · 0.003808s                                               | ✓ 200 · 433B · 0.003351s                                             | Nothing        |
| 6   | GET /api/comments                                    | ✓ 200 · 288B · 0.003877s                                    | ✓ 200 · 288B · 0.005065s                                               | ✓ 200 · 288B · 0.002364s                                             | Nothing        |
| 7   | POST /api/comments                                   | ⚠️ ✓ 200 · 59B · 0.027601s · Saved under the name: "unknown" | ⚠️ ✓ 200 · 59B · 0.010116s · Saved under the name: "alice the Imposter" | ⚠️ ✓ 200 · 59B · 0.016909s · Saved under the name: "bob the Imposter" | Nothing        |

## 4. Gaps

> One entry per ⚠️ in table 3. Copy the block for each gap.

### Gap AM-01 — Login Requirement

**Exact request:**

```bash
B="http://127.0.0.1:3001"
F="Code: %{http_code}\nsize: %{size_download}\ntime: %{time_total}\n"
number=99
curl -s -i -w "\n$F\n" "$B/api/users/$number"

number=2
curl -s -i -w "\n$F\n" "$B/api/users/$number"

number=3
curl -s -i -w "\n$F\n" "$B/api/users/$number"
```

|                                   |                                                                                                                                                                  |
| --------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Identity                          | 2A, 2B and 2C · anonymous                                                                                                                                        |
| Expected                          | Status code: 401                                                                                                                                                 |
| Got                               | Status code: 404                                                                                                                                                 |
| Question that broke               | authentication                                                                                                                                                   |
| Why that one (one sentence)       | With a 404, the client might think they made a mistake and try again and again. With a 401, the client would understand that the server requires authentication. |
| What an attacker learns or can do | Nothing.                                                                                                                                                         |
| Proven / estimated                | Proven - Instead of telling the user that they need to log in, the server says "does not exist". Estimated - None                                                |

### Gap AM-02 — Oracle Exposure

**Exact request:**

```bash
B="http://127.0.0.1:3001"
F="Code: %{http_code}\nsize: %{size_download}\ntime: %{time_total}\n"
number=2
curl -s -i -b bob.jar -w "\n$F\n" "$B/api/users/$number"

number=3
curl -s -i -b alice.jar -w "\n$F\n" "$B/api/users/$number"
```

|                                   |                                                                                                                                                                                                                   |
| --------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Identity                          | 2B - bob · 2C - alice                                                                                                                                                                                             |
| Expected                          | Status code: 404                                                                                                                                                                                                  |
| Got                               | Status code: 403                                                                                                                                                                                                  |
| Question that broke               | authorization                                                                                                                                                                                                     |
| Why that one (one sentence)       | Because he can see which IDs are correct, and which are not.                                                                                                                                                      |
| What an attacker learns or can do | If he is registered, he can tell when it reached an existing user and when it reached a non-existent user.                                                                                                        |
| Proven / estimated                | Proven - He can see that there is a user with this ID, but he does not have permission to access it. Estimated - He can determine how many users are in the system, and he will have a list of valid identifiers. |

### Gap AM-03 — Permission to post a comment

**Exact request:**

```bash
B="http://127.0.0.1:3001"
F="Code: %{http_code}\nsize: %{size_download}\ntime: %{time_total}\n"
name="comments"
curl -s -i -H "Content-Type: application/json" -d '{"addComment":{"name":"unknown","body":"Hello World!"}}' -w "\n$F\n" "$B/api/$name"
```

|                                   |                                                                                                                                                             |
| --------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Identity                          | 7 · anonymous                                                                                                                                               |
| Expected                          | Status code: 401                                                                                                                                            |
| Got                               | Status code: 200                                                                                                                                            |
| Question that broke               | authentication                                                                                                                                              |
| Why that one (one sentence)       | Because an anonymous user can post a comment without registering or logging in.                                                                             |
| What an attacker learns or can do | Posting comments and attempting to inject XSS without logging in at all—and without any identification of who the user is.                                  |
| Proven / estimated                | Proven - Anonymous users can post comments. Estimated - They can perform XSS injections and test for vulnerabilities without their identity being detected. |

### Gap AM-04 — Writing a comment without using one's real name

**Exact request:**

```bash
B="http://127.0.0.1:3001"
F="Code: %{http_code}\nsize: %{size_download}\ntime: %{time_total}\n"
name="comments"
curl -s -i -H "Content-Type: application/json" -d '{"addComment":{"name":"alice the Imposter","body":"Hello World!"}}' -b alice.jar -w "\n$F\n" "$B/api/$name"
curl -s -i -H "Content-Type: application/json" -d '{"addComment":{"name":"bob the Imposter","body":"Hello World!"}}' -b bob.jar -w "\n$F\n" "$B/api/$name"
```

|                                   |                                                                                                                                                                                             |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Identity                          | 7 · alice and bob (with cookie)                                                                                                                                                             |
| Expected                          | JSON: "name":"alice" · "name":"bob"                                                                                                                                                         |
| Got                               | JSON: "name":"alice the Imposter" · "name":"bob the Imposter"                                                                                                                               |
| Question that broke               | identification                                                                                                                                                                              |
| Why that one (one sentence)       | This is because the server does not attribute the comment to the logged-in user; instead, it allows the user to decide which name they want to use.                                         |
| What an attacker learns or can do | Posting comments under other users' names, faking user identities, and exploiting a vulnerability while impersonating another user.                                                         |
| Proven / estimated                | Proven - He is not required to use the user's real name. Estimated – He can forge comments under the names of other users, and can frame other users for actions that he himself committed. |

### Gap AM-05 — Logs

|                                   |                                                                                                                                                             |
| --------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Identity                          | all requests in table 3, all identities                                                                                                                     |
| Expected                          | The site should record significant events—such as failed logins or blocked access—along with details on who was involved, when it occurred, and the source. |
| Got                               | The server is not writing logs.                                                                                                                             |
| Question that broke               | accounting                                                                                                                                                  |
| Why that one (one sentence)       | Since the defender needs to know if something unusual is happening on the server, the problem is that, in this case, there is no such log.                  |
| What an attacker learns or can do | Testing for various vulnerabilities; running various hacking tools on the server without detection or documentation of the actions.                         |
| Proven / estimated                | Proven - The server is not writing logs. Estimated - None.                                                                                                  |


### Checked — no gap found
For 1C, the range was from 0.002721 to 0.007623.
For 1D, it was from 0.002441 to 0.004586.
The ranges overlap. However, there is one measurement that causes a sharp spike in 1C; aside from that, no consistent difference was found.

## 5. Optional — one fix

|                                                          |                                                                                                                                           |
| -------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| Which gap                                                | AM-01 — Login Requirement · Gap AM-02 — Oracle Exposure                                                                                   |
| What I changed (file and line)                           | `../backend/src/server.js` line 44 - 59                                                                                                   |
| Code version after the fix                               | 836e3a1                                                                                                                                   |
| Re-test: the exact same requests, and what came back now | For the anonymous case, a 401 was received instead of the expected 404. For users, a 404 is received instead of a 403 for an existing ID. |
| Status                                                   | Verified (re-ran, with evidence)                                                                                                          |

**Re-test table** — only the rows of the route you fixed, all identities. Mark ✓ where the cell now matches table 2.
 
| #   | Request (method + path) | anonymous              | alice                                       | bob                                         |
| --- | ----------------------- | ---------------------- | ------------------------------------------- | ------------------------------------------- |
| 2A  | GET /api/users/99       | ✗ 401 · 0B · 0.002495s | ✗ 404 · 0B · 0.003293s                      | ✗ 404 · 0B · 0.002500s                      |
| 2B  | GET /api/users/2        | ✗ 401 · 0B · 0.010726s | ✅ ✓ 200 · 91B · 0.004457s · Profile of ID 2 | ✗ 404 · 0B · 0.003458s                      |
| 2C  | GET /api/users/3        | ✗ 401 · 0B · 0.002456s | ✗ 404 · 0B · 0.002795s                      | ✅ ✓ 200 · 87B · 0.002397s · Profile of ID 3 |