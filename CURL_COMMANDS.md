# FastAPI Assignment - cURL Workflow

This file contains the exact sequential workflow for testing the API using cURL.
Ensure the application is running locally on port `8001` before executing these.

---

### ⚙️ Step 1: System Setup

**1. Seed the Database**
Creates the `admin@example.com` and `jamesbond@example.com` users.
```bash
curl -X POST "http://127.0.0.1:8001/dev/seed/users"
```

---

### 👑 Step 2: Admin Operations

**2. Initiate Admin Login**
Triggers a 2FA code email.
```bash
curl -X POST "http://127.0.0.1:8001/auth/login" \
     -H "Content-Type: application/json" \
     -d '{"email":"admin@example.com", "password":"Password123!"}'
```

**3. Retrieve Admin 2FA Code**
Reads the simulated email inbox to get the 6-digit code.
```bash
curl -X GET "http://127.0.0.1:8001/dev/email-logs/latest"
```

**4. Verify Admin & Get Token**
*Replace `<6-DIGIT-CODE>` with the code from Step 3.*
```bash
curl -X POST "http://127.0.0.1:8001/auth/verify-2fa" \
     -H "Content-Type: application/json" \
     -d '{"email":"admin@example.com", "code":"<6-DIGIT-CODE>"}'
```

**5. Create Tasks (Admin Only)**
*Replace `<ADMIN_TOKEN>` with the `access_token` from Step 4. Run this 5 times to create 5 tasks.*
```bash
curl -X POST "http://127.0.0.1:8001/tasks" \
     -H "Authorization: Bearer <ADMIN_TOKEN>" \
     -H "Content-Type: application/json" \
     -d '{"title":"Top Secret Mission", "priority":"urgent"}'
```

**6. Assign Tasks to James Bond (Admin Only)**
*Assigns tasks with IDs 1, 2, and 3 to James Bond.*
```bash
curl -X POST "http://127.0.0.1:8001/tasks/assign" \
     -H "Authorization: Bearer <ADMIN_TOKEN>" \
     -H "Content-Type: application/json" \
     -d '{"task_ids":[1, 2, 3], "assign_to_email":"jamesbond@example.com"}'
```

---

### 🕵️ Step 3: Staff Operations (James Bond)

**7. Initiate Staff Login**
```bash
curl -X POST "http://127.0.0.1:8001/auth/login" \
     -H "Content-Type: application/json" \
     -d '{"email":"jamesbond@example.com", "password":"Password123!"}'
```

**8. Retrieve Staff 2FA Code**
```bash
curl -X GET "http://127.0.0.1:8001/dev/email-logs/latest"
```

**9. Verify Staff & Get Token**
*Replace `<6-DIGIT-CODE>` with the new code from Step 8.*
```bash
curl -X POST "http://127.0.0.1:8001/auth/verify-2fa" \
     -H "Content-Type: application/json" \
     -d '{"email":"jamesbond@example.com", "code":"<6-DIGIT-CODE>"}'
```

**10. Test Security Constraints (Should return 403 Forbidden)**
*Staff cannot create tasks. Replace `<JAMES_BOND_TOKEN>` with token from Step 9.*
```bash
curl -X POST "http://127.0.0.1:8001/tasks" \
     -H "Authorization: Bearer <JAMES_BOND_TOKEN>" \
     -H "Content-Type: application/json" \
     -d '{"title":"Attempting to break rules", "priority":"low"}'
```

**11. View Assigned Tasks**
*Run this twice to test cache miss vs cache hit.*
```bash
curl -X GET "http://127.0.0.1:8001/tasks/view-my-tasks" \
     -H "Authorization: Bearer <JAMES_BOND_TOKEN>"
```
