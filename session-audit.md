# Session Audit — leaky-notes

## Test details

|                |                                                                                           |
| -------------- | ----------------------------------------------------------------------------------------- |
| Date           | 06/12/2026 - 08/12/2026                                                                   |
| Code version   | 698aecd                                                                                   |
| Environment    | WSL, `http://127.0.0.1:3001`                                                              |
| Starting state | Seeded before step 1. sa/ was empty; am/alice.jar and am/bob.jar (late November) existed. |
| Method         | black-box requests with curl + white-box reads of the SQLite DB                           |

## 1. Checks by lifecycle stage

Predictions were written before each run. "Should" comes from the session-management lesson; "Does" is the observed evidence.

| #   | Stage   | What was checked                           | Prediction                | Should                                        | Does (evidence)                                                                                     | Gap                    |
| --- | ------- | ------------------------------------------ | ------------------------- | --------------------------------------------- | --------------------------------------------------------------------------------------------------- | ---------------------- |
| 1A  | Born    | Token length and entropy                   | 64 Bytes · 256 Bit        | ≥ 128 Bit (16 Bytes), from a CSPRNG           | 64 hex chars = 32 Bytes = 256 Bit                                                                   | Checked — no gap found |
| 1B  | Born    | Two logins → related values?               | No                        | No                                            | No                                                                                                  | Checked — no gap found |
| 1C  | Travels | `Set-Cookie` attributes                    | Path:"/"; Samesite=Strict | Path=/; HttpOnly; Secure; SameSite=Strict     | Path=/; HttpOnly; SameSite=Strict — no Secure, no Max-Age/Expires (jar field 5 = 0)                 | SA-01                  |
| 2A  | Born    | Made-up token on `/api/me/`                | ✗ 401 (Probaly) OR ✓ 200  | ✗ 401                                         | ✗ 401                                                                                               | Checked — no gap found |
| 2B  | Born    | Login while sending a made-up token        | ✗ 401 · With no token     | ✓ 200 · new token, not attacker123            | ✓ 200 · Set-Cookie: session=75245f… (new token, not attacker123)                                    | Checked — no gap found |
| 2C  | Dies    | Previous session after a new login         | ✓ 200                     | ✗ 401                                         | ✓ 200                                                                                               | SA-02                  |
| 3A  | Stored  | Sessions table columns                     | user_id and session_id    | user_id, token_hash, created_at and last_seen | user_id and session_id                                                                              | SA-03                  |
| 3B  | Stored  | Token stored as-is or hashed               | as-is                     | hashed                                        | as-is (If the value had been hashed, the table would have contained a completely different string.) | SA-04                  |
| 3C  | Dies    | Number of rows in sessions vs. logins done | 2 lines                   | delete all the old sessions                   | 47 rows                                                                                             | SA-03                  |
| 4A  | Dies    | Token from the public repo (late Nov)      | ✗ 401                     | ✗ 401                                         | ✓ 200                                                                                               | SA-03                  |
| 5A  | Dies    | Session after `npm run seed`               | ✓ 200                     | ✗ 401                                         | ✓ 200                                                                                               | SA-05                  |
| 5B  | Checked | Orphan session on `/api/me/`               | ✗ 401                     | ✗ 401                                         | ✓ 200 · empty body {} (no user)                                                                     | SA-06                  |
| 5C  | Checked | Orphan session on `/api/users/99`          | ✗ 404                     | ✗ 401                                         | No response — request hung until the 5s timeout (code 000, curl exit 28)                            | SA-07                  |

## 2. Gaps

### Gap SA-01 — Session cookie lacks the Secure flag

**Exact request:**

```bash
B=http://127.0.0.1:3001
curl -i -X POST -c a1.jar -H "username: alice" -H "password: dummy-alice-password" "$B/api/login"
```

|                        |                                                                                                                                                                                                                                                                        |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Check (row in table 1) | 1C                                                                                                                                                                                                                                                                     |
| Stage                  | Travels                                                                                                                                                                                                                                                                |
| Expected               | Path=/; HttpOnly; Secure; SameSite=Strict                                                                                                                                                                                                                              |
| Got                    | Path=/; HttpOnly; SameSite=Strict                                                                                                                                                                                                                                      |
| What an attacker gains | In HTTP requests, data is not encrypted. Therefore, if an entity carries out a "man-in-the-middle" attack, they can view the traffic. Furthermore, the browser sends the session cookie in plain text—unencrypted.                                                     |
| Proven / Estimated     | Proven – The Set-Cookie header has no Secure flag (tested on localhost without HTTPS). Estimated – In a deployment where any http:// URL is reachable, the browser sends the session cookie in cleartext; an attacker on the network takes it and logs in as the user. |

### Gap SA-02 — A new login does not invalidate the previous session

**Exact request:**

```bash
curl -s -X POST -H "username: bob" -H "password: dummy-bob-password" -b a1.jar -c a1-then-bob.jar -o /dev/null "$B/api/login"
curl -s -b a1.jar "$B/api/me/"
```

|                        |                                                                                                                                                                                                      |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Check (row in table 1) | 2C                                                                                                                                                                                                   |
| Stage                  | Dies                                                                                                                                                                                                 |
| Expected               | ✗ 401                                                                                                                                                                                                |
| Got                    | ✓ 200                                                                                                                                                                                                |
| What an attacker gains | On a shared computer, Alice did not log out, and Bob logged in after her. Alice's token continues to work for anyone who possesses a copy of it.                                                     |
| Proven / Estimated     | Proven – Previous tokens are not deleted after the user logs in again. Estimated – Someone could use a previous token to log in without any issues, and could continue using it without restriction. |

### Gap SA-03 — There is no time limit for the token.

**Exact request:**

```bash
sqlite3 ../backend/data/leaky-notes.db ".schema sessions"
sqlite3 ../backend/data/leaky-notes.db "SELECT COUNT(*) FROM sessions;"
curl -s -i -b ../am/alice.jar "$B/api/me/"
```

|                        |                                                                                                                                                                          |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Check (row in table 1) | 3A · 3C · 4A                                                                                                                                                             |
| Stage                  | Dies                                                                                                                                                                     |
| Expected               | user_id, session_id (After the fix of SA-04: "token_hash"), created_at and last_seen (Checking whether the token has expired.) · delete all the old sessions · ✗ 401     |
| Got                    | user_id and session_id (There is no check to see if the token has expired.) · 47 rows, including tokens from late November · ✓ 200                                       |
| What an attacker gains | Valid tokens have no time limit. Therefore, he can use them without a deadline.                                                                                          |
| Proven / Estimated     | Proven – The token from the public repo still works. Estimated – It is possible to use someone else's token indefinitely (without a time limit) without their knowledge. |

### Gap SA-04 — The token in the database isn't hashed 

**Exact request:**

```bash
sqlite3 ../backend/data/leaky-notes.db "SELECT user_id, substr(session_id, 1, 12) FROM sessions;"
tail -n 1 a1.jar | cut -f7 | cut -c1-12
```

|                        |                                                                                                                                                                                                    |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Check (row in table 1) | 3B                                                                                                                                                                                                 |
| Stage                  | Stored                                                                                                                                                                                             |
| Expected               | hashed (token_hash)                                                                                                                                                                                |
| Got                    | as-is — first 12 chars in the DB match the cookie value in a1.jar.                                                                                                                                 |
| What an attacker gains | If an attacker discovers an SQL Injection (present in the project) and manages to access the database, they can view the sessions of all users.                                                    |
| Proven / Estimated     | Proven – Sessions in the database are not hashed; therefore, anyone with access to the database can view them. Estimated – An attacker could access this via an SQL Injection or some other means. |

### Gap SA-05 — `npm run seed` does not clear the `sessions` table.

**Exact request:**

```bash
curl -s -X POST -H "username: alice" -H "password: dummy-alice-password" -c fresh.jar "$B/api/login"
(cd ../backend && npm run seed)
curl -s -i -b fresh.jar "$B/api/me/"
```

|                        |                                                                                                                                                                                                                                                                                                                                                          |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Check (row in table 1) | 5A                                                                                                                                                                                                                                                                                                                                                       |
| Stage                  | Dies                                                                                                                                                                                                                                                                                                                                                     |
| Expected               | ✗ 401                                                                                                                                                                                                                                                                                                                                                    |
| Got                    | ✓ 200                                                                                                                                                                                                                                                                                                                                                    |
| What an attacker gains | An attacker possesses an old token, and the user account associated with that token has been deleted; however, the attacker's token remains active.                                                                                                                                                                                                      |
| Proven / Estimated     | Proven – Sessions survive a reset of the users table and become linked to whoever is assigned the same `user_id`. Estimated – (1) a deleted or banned account keeps a working session; (2) a recycled user_id lets an old session open a new user's account (In leaky-notes itself there is no account deletion, so there is no practical impact today). |

### Gap SA-06 — Server response to an orphaned session

**Exact request:**

```bash
sqlite3 ../backend/data/leaky-notes.db "INSERT INTO sessions (session_id, user_id) VALUES ('orphan-test', 99);"
curl -s -i --max-time 5 -b "session=orphan-test" "$B/api/me/"
```

|                        |                                                                                                                                                                                                                                     |
| ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Check (row in table 1) | 5B                                                                                                                                                                                                                                  |
| Stage                  | Checked                                                                                                                                                                                                                             |
| Expected               | ✗ 401                                                                                                                                                                                                                               |
| Got                    | ✓ 200 empty body {} (no user)                                                                                                                                                                                                       |
| What an attacker gains | In leaky-notes: nothing practical — accounts cannot be deleted, and comments need no login anyway (AM-03).                                                                                                                          |
| Proven / Estimated     | Proven – The server returns 200 with {} for a session whose user does not exist. Estimated – In a system that deletes or blocks accounts, a removed user stays authenticated on any route that only checks that the session exists. |

### Gap SA-07 — Request hangs when the session's user does not exist
 
**Exact request:**
 
```bash
sqlite3 ../backend/data/leaky-notes.db "INSERT INTO sessions (session_id, user_id) VALUES ('orphan-test', 99);"
curl -s -i --max-time 5 -b "session=orphan-test" -w "\ncode: %{http_code}\n" "$B/api/users/99"
echo "curl exit code: $?"
```
 
|                        |                                                                                                                                                                                          |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Check (row in table 1) | 5C                                                                                                                                                                                       |
| Stage                  | Checked                                                                                                                                                                                  |
| Expected               | ✗ 401                                                                                                                                                                                    |
| Got                    | No response — request hung until the 5s timeout (code 000, curl exit 28)                                                                                                                 |
| What an attacker gains | In leaky-notes: nothing practical — an attacker cannot create a session for a missing user without DB access. In general: many such requests could tie up server connections.            |
| Proven / Estimated     | Proven – The server never answered; curl gave up after the 5s limit we set (code 000, exit 28). Estimated – A large number of such hanging requests could slow down or block the server. |


## 3. Fix later

Open fixes from this audit and from access-matrix.md.

- [ ] SA-01 - Add the Secure flag to the session cookie (requires serving the app over HTTPS).
- [ ] SA-02 - On login, if the request carries a session cookie, delete that session from the DB before issuing the new token.
- [ ] SA-03 - Add `created_at` and `last_seen` columns to the `sessions` table. Create a check function to determine whether the token has expired—indicating that re-authentication is required—or if the same token can continue to be used. Add a cleanup that deletes expired rows (3C).
- [ ] SA-04 - Before saving the session to the database, hash it, and rename the column to `token_hash`.
- [ ] SA-05 - Clear the sessions table in seed.js; in general, delete a user's sessions whenever the user is deleted or reset.
- [ ] SA-06 - Check that the session's user exists in the users table; if not, delete the session and return 401.
- [ ] SA-07 - Add a final branch that returns 401 for any case the other branches don't handle (fail closed).
- [ ] AM-03 - Add a condition whereby a user cannot post a comment if they are not logged in.
- [ ] AM-04 - Remove the requirement to enter a username when sending a message. Instead, retrieve the user identity from the currently logged-in user (via token validation).
- [ ] AM-05 - Add a `logs.txt` file, in which the server will record all sensitive actions that occurred on the server.