# Cancelable Biometric Template Protection

Face authentication system that protects biometric templates using cancelable transforms and AES-GCM encryption. If the database leaks, templates can be revoked and reissued with a new key, unlike a real face which cannot be changed.

## Problem
Passwords can be changed after a leak. Faces cannot. Storing raw face templates in a database is therefore a permanent risk.

## Architecture
![Architecture](screenshots/architecture-diagram.png)

## Solution
- Face detection using YuNet
- Face embedding (128-d) using SFace
- Cancelable transform using a per-user secret key
- AES-GCM encryption before storage
- Liveness check using head movement
- Template revocation and reissue with a new key

## How It Works
1. Enroll: capture face, generate embedding, transform, encrypt, store
2. Verify: capture face, check liveness, transform, compare score
3. Revoke: change the user key and generate a new template version

## Features
- Enroll, verify and revoke users
- Access granted / denied based on similarity score
- Encrypted template storage, no raw face stored
- Unknown face capture and attendance logging

## Tech Stack
Python, OpenCV, YuNet, SFace, AES-GCM

