# Session Audit — leaky-notes

## Test details

|                |                                                                                                       |
| -------------- | ----------------------------------------------------------------------------------------------------- |
| Date           | 06/12/2026 & 07/12/2026                                                                               |
| Code version   | 698aecd                                                                                               |
| Environment    | WSL, `http://127.0.0.1:3001`                                                                          |
| Starting state | did you seed before starting? Yes. · which jar files existed? Jar files do not exist in the sa folder |
| Method         | black-box requests with curl + white-box reads of the SQLite DB                                       |

## 1. Checks by lifecycle stage

One row per check. Write your **prediction** before you run, then what happened.
"Should" comes from the lesson (section 5.3 and 6). "Does" is what you saw, with the evidence (status code, header, DB row).

| #   | Stage   | What was checked                           | Prediction                | Should                            | Does (evidence)                   | Gap |
| --- | ------- | ------------------------------------------ | ------------------------- | --------------------------------- | --------------------------------- | --- |
| 1A  | Born    | Token length and entropy                   | 64 Bytes · 256 Bit        | 128 Bytes · 512 Bit               | 64 Bytes · 256 Bit                | ⚠️   |
| 1B  | Born    | Two logins → related values?               | No                        | No                                | No                                |     |
| 1C  | Travels | `Set-Cookie` attributes                    | Path:"/"; Samesite=Strict | Path=/; HttpOnly; SameSite=Strict | Path=/; HttpOnly; SameSite=Strict |     |
| 2A  | Born    | Made-up token on `/api/me/`                | ✗ 401 (Probaly) OR ✓ 200  | ✗ 401                             | ✗ 401                             |     |
| 2B  | Born    | Login while sending a made-up token        | ✗ 401                     | ✗ 401                             | ✗ 401                             |     |
| 2C  | Dies    | Previous session after a new login         | ✓ 200                     | ✗ 401                             | ✓ 200                             | ⚠️   |
| 3A  | Stored  | Sessions table columns                     | user_id and session_id    | user_id and hash                  | user_id and session_id            | ⚠️   |
| 3B  | Stored  | Token stored as-is or hashed               | as-is                     | hashed                            | as-is                             | ⚠️   |
| 3C  | Dies    | Number of rows in sessions vs. logins done | 2 lines                   | 2 lines                           | 47 lines                          | ⚠️   |
| 4A  | Dies    | Token from the public repo (late Nov)      | ✗ 401                     | ✗ 401                             | ✓ 200                             | ⚠️⚠️  |
| 5A  | Dies    | Session after `npm run seed`               | ✓ 200                     | ✗ 401                             | ✓ 200                             | ⚠️   |
| 5B  | Checked | Orphan session on `/api/me/`               | ✗ 401                     | ✗ 401                             | ✓ 200                             | ⚠️   |
| 5C  | Checked | Orphan session on `/api/users/99`          | ✗ 404                     | ✗ 401                             | ✗ exit code: 28                   | ⚠️   |

Use "Checked — no gap found" in the Gap column when Should = Does.

## 2. Gaps

Copy this block for every gap (SA-01, SA-02, ...).

### Gap SA-0X — (short name)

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
| Proven / estimated     |                                          |

## 3. Fix later

Add the SA gaps here, together with AM-03, AM-04 and AM-05 from `access-matrix.md`. No fixes today.

- [ ]