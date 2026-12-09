# Session Audit — leaky-notes

## Test details

|                |                                                                                                                                                         |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Date           | 06/12/2026 & 07/12/2026                                                                                                                                 |
| Code version   | 698aecd                                                                                                                                                 |
| Environment    | WSL, `http://127.0.0.1:3001`                                                                                                                            |
| Starting state | did you seed before starting? Yes. · which jar files existed? Seeded before step 1. sa/ was empty; am/alice.jar and am/bob.jar (late November) existed. |
| Method         | black-box requests with curl + white-box reads of the SQLite DB                                                                                         |

## 1. Checks by lifecycle stage

One row per check. Write your **prediction** before you run, then what happened.
"Should" comes from the lesson (section 5.3 and 6). "Does" is what you saw, with the evidence (status code, header, DB row).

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
| 3C  | Dies    | Number of rows in sessions vs. logins done | 2 lines                   | delete all the old sessions                   | 47 lines                                                                                            | SA-02                  |
| 4A  | Dies    | Token from the public repo (late Nov)      | ✗ 401                     | ✗ 401                                         | ✓ 200                                                                                               | SA-02                  |
| 5A  | Dies    | Session after `npm run seed`               | ✓ 200                     | ✗ 401                                         | ✓ 200                                                                                               | SA-05                  |
| 5B  | Checked | Orphan session on `/api/me/`               | ✗ 401                     | ✗ 401                                         | ✓ 200 · empty body {} (no user)                                                                     | SA-06                  |
| 5C  | Checked | Orphan session on `/api/users/99`          | ✗ 404                     | ✗ 401                                         | No response — request hung until the 5s timeout (code 000, curl exit 28)                            | SA-06                  |

Use "Checked — no gap found" in the Gap column when Should = Does.

## 2. Gaps

### Gap SA-01 — Secure in the cookie

**Exact request:**

```bash
B=http://127.0.0.1:3001
name="alice"
num-=1
curl -i -X POST -c a$num.jar -H "username: $name" -H "password: dummy-$name-password" "$B/api/login"

name="bob"
num-=2
curl -i -X POST -c a$num.jar -H "username: $name" -H "password: dummy-$name-password" "$B/api/login"
```

|                        |                                                                                                                                                                                             |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Check (row in table 1) | 1C                                                                                                                                                                                          |
| Stage                  | Travels                                                                                                                                                                                     |
| Expected               | Path=/; HttpOnly; Secure; SameSite=Strict                                                                                                                                                   |
| Got                    | Path=/; HttpOnly; SameSite=Strict                                                                                                                                                           |
| What an attacker gains | In HTTP requests, the data is not encrypted. Therefore, if someone is performing a "man-in-the-middle" attack and can see the traffic, they can view the request—because it is unencrypted. |
| Proven / Estimated     | Proven – HTTP requests will not be encrypted. Estimated – An attacker positioned between the browser and the server can view the requests and use them maliciously.                         |

### Gap SA-02 — A new connection does not invalidate the previous session.

**Exact request:**

```bash
sqlite3 ../backend/data/leaky-notes.db "SELECT COUNT(*) FROM sessions;"
```

|                        |                                                                                                                                                                                                      |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Check (row in table 1) | 2C                                                                                                                                                                                                   |
| Stage                  | Dies                                                                                                                                                                                                 |
| Expected               | ✗ 401                                                                                                                                                                                                |
| Got                    | ✓ 200                                                                                                                                                                                                |
| What an attacker gains | You can use the previous token without any issues, even after the user has logged back in.                                                                                                           |
| Proven / Estimated     | Proven – Previous tokens are not deleted after the user logs in again. Estimated – Someone could use a previous token to log in without any issues, and could continue using it without restriction. |

### Gap SA-03 — There is no time limit for the token.

**Exact request:**

```bash
sqlite3 data/leaky-notes.db "SELECT COUNT(*) FROM sessions;"
```

|                        |                                                                                                                                                         |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Check (row in table 1) | 3A · 3C · 4A                                                                                                                                            |
| Stage                  | Dies                                                                                                                                                    |
| Expected               | user_id, token_hash, created_at and last_seen (Checking whether the token has expired.) · delete all the old sessions · ✗ 401                           |
| Got                    | user_id and session_id (There is no check to see if the token has expired.) · 47 lines (45 lines of old sessions) · ✓ 200                               |
| What an attacker gains | Valid tokens have no time limit. Therefore, he can use them without a deadline.                                                                         |
| Proven / Estimated     | Proven – Tokens have no time limit. Estimated – It is possible to use someone else's token indefinitely (without a time limit) without their knowledge. |

### Gap SA-04 — The token in the datatbace isn't hashed 

**Exact request:**

```bash
sqlite3 data/leaky-notes.db "SELECT user_id, substr(session_id, 1, 12) FROM sessions;"
```

|                        |                                                                                                                                                                                                        |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Check (row in table 1) | 3A                                                                                                                                                                                                     |
| Stage                  | Stored                                                                                                                                                                                                 |
| Expected               | user_id, token_hash, created_at and last_seen                                                                                                                                                          |
| Got                    | user_id and session_id                                                                                                                                                                                 |
| What an attacker gains | If an attacker discovers an XSS vulnerability (present in the project) and manages to access the database, they can view the sessions of all users.                                                    |
| Proven / Estimated     | Proven – Sessions in the database are not hashed; therefore, anyone with access to the database can view them. Estimated – An attacker could access this via an XSS vulnerability or some other means. |

### Gap SA-05 — `npm run seed` does not clear the `sessions` table.

**Exact request:**

```bash
B=http://127.0.0.1:3001
curl -s -X POST -H "username: alice" -H "password: dummy-alice-password" -c fresh.jar "$B/api/login"
{"username":"alice","success":true}
```

|                        |                                                                                                                                                                                                                                                                                                                                                                                              |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Check (row in table 1) | 5A                                                                                                                                                                                                                                                                                                                                                                                           |
| Stage                  | Dies                                                                                                                                                                                                                                                                                                                                                                                         |
| Expected               | ✗ 401                                                                                                                                                                                                                                                                                                                                                                                        |
| Got                    | ✓ 200                                                                                                                                                                                                                                                                                                                                                                                        |
| What an attacker gains | The account has been deleted, but the token is still valid. Therefore, an attacker could potentially do something with it.                                                                                                                                                                                                                                                                   |
| Proven / Estimated     | Proven – Sessions survive a reset of the users table and become linked to whoever is assigned the same `user_id`. Estimated – In a real-world system where accounts are deleted or identifiers are recycled, this enables one of the two scenarios mentioned above. In the "leaky-notes" application itself, an attacker cannot trigger this, as there is no mechanism for account deletion. |

### Gap SA-06 — Server response to an orphaned session

**Exact request:**

```bash
B=http://127.0.0.1:3001
sqlite3 ../backend/data/leaky-notes.db "INSERT INTO sessions (session_id, user_id) VALUES ('orphan-test', 99);"
```

|                        |                                                                                                                                                                                                                |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Check (row in table 1) | 5B                                                                                                                                                                                                             |
| Stage                  | Checked                                                                                                                                                                                                        |
| Expected               | ✗ 401                                                                                                                                                                                                          |
| Got                    | ✓ 200 empty body {} (no user)                                                                                                                                                                                  |
| What an attacker gains | A deleted user can actually remain logged in.                                                                                                                                                                  |
| Proven / Estimated     | Proven – The server returned 200 with {}. Estimated – A deleted or blocked user remains "verified" in any code path that only checks for the existence of a session. In other words, the block is ineffective. |


### Gap SA-07 — 
 
**Exact request:**
 
```bash
 
```
 
|                        |                                                                                                                                              |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| Check (row in table 1) | 5C                                                                                                                                           |
| Stage                  | Checked                                                                                                                                      |
| Expected               | ✗ 401                                                                                                                                        |
| Got                    | No response — request hung until the 5s timeout (code 000, curl exit 28)                                                                     |
| What an attacker gains | The attacker can exploit this to crash the server.                                                                                           |
| Proven / Estimated     | Proven – The request did not receive a response within 5 seconds (000, 28). Estimated – The server could crash under the volume of requests. |

<!-- ### Gap SA-0X — (short name)
 
**Exact request:**
 
```bash
 
```
 
|                        |                                          |
| ---------------------- | ---------------------------------------- |
| Check (row in table 1) |                                          |
| Stage                  | born / stored / travels / checked / dies |
| Expected               |                                          |
| Got                    |                                          |
| What an attacker gains |                                          |
| Proven / Estimated     |                                          | --> |


## 3. Fix later

Add the SA gaps here, together with AM-03, AM-04 and AM-05 from `access-matrix.md`. No fixes today.

- [ ]