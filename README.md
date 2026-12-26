# STUDYVERSE full-stack project

## Run
1. Install Python 3.10+.
2. Extract the ZIP and open a terminal in `STUDYVERSE_FULL_STACK_PROJECT`.
3. Run `python server.py`.
4. Open http://localhost:8000.

No third-party Python packages are needed.

## Included
Responsive frontend, Classes 6–12 selectors, five learning modes, starter chapter data, sample quiz, account registration/sign-in, SQLite persistence for notes/bookmarks/progress/quiz attempts, and the approved feature catalogue.

## Honest implementation status
This is a full-stack development foundation, not a finished production platform. Many specialist features listed in the catalogue (AI, OCR, 3D, multiplayer, online friends/leaderboard, parent/teacher portals, etc.) still need their own engines/services. Chapter coverage is incomplete and must be checked against the current official NCERT/CBSE editions. Sample quiz questions are illustrative, not a full question bank.

Before public release, add HTTPS hosting, persistent/expiring sessions, account recovery, email verification, rate limiting, CSRF protection, privacy/safeguarding policies, production database/backups, verified educational content and security/accessibility reviews. Not yet an Android APK.


## Included files
- `server.py`: local Python HTTP server and SQLite-backed starter API.
- `public/index.html`, `public/style.css`, `public/app.js`: browser interface.
- `public/manifest.webmanifest` and `public/sw.js`: PWA metadata and service-worker starter files.
- `.gitignore`: excludes local/runtime files.

This is a starter foundation, not the finished full STUDYVERSE product and not a built APK. The complete requested feature set, full NCERT/CBSE chapter catalogues, production authentication/security, and cloud deployment still need implementation.
