# Security Notes for RailYatriX

## Intentional Vulnerabilities (For Educational/Testing Purposes)

This application contains intentional security vulnerabilities designed for security testing and educational purposes. **DO NOT use in production.**

### 1. Hardcoded Secrets (config.py)
- **Issue**: JWT secret key hardcoded in source code
- **Location**: `app/core/config.py`
- **Impact**: Secret key exposed in version control
- **Fix**: Use environment variables and secrets management systems

### 2. SQL Injection (train_service.py)
- **Issue**: String concatenation in SQL queries
- **Location**: `app/services/train_service.py:search_trains()`
- **Impact**: Database can be queried or modified by attackers
- **Fix**: Use parameterized queries with SQLAlchemy

### 3. Missing Authentication (routers/)
- **Issue**: Many endpoints don't verify user authentication
- **Location**: Multiple routers (bookings, payments, PNR)
- **Impact**: Unauthorized access to sensitive data
- **Fix**: Implement proper JWT validation on all endpoints

### 4. Weak Password Reset (security.py)
- **Issue**: Simple time-based token, no proper expiration check
- **Location**: `app/core/security.py:verify_password_reset_token()`
- **Impact**: Password reset tokens can be reused or extended
- **Fix**: Implement secure token generation and storage

### 5. Insecure Direct Object Reference (IDOR) - Bookings
- **Issue**: No validation that user owns the booking
- **Location**: `app/routers/bookings.py:get_booking()`
- **Impact**: Users can access other users' bookings
- **Fix**: Validate user_id matches booking.user_id

### 6. IDOR - Payments
- **Issue**: Payment status accessible without ownership check
- **Location**: `app/routers/payments.py:get_payment_status()`
- **Impact**: Users can check any payment status
- **Fix**: Add authorization checks

### 7. PNR Exposure Without Authentication
- **Issue**: PNR details accessible without authentication
- **Location**: `app/routers/pnr.py:get_pnr_details()`
- **Impact**: Personal information exposed publicly
- **Fix**: Require authentication and verify ownership

### 8. Insecure File Upload (file_handling.py)
- **Issue**: Only extension validation, no content verification
- **Location**: `app/utils/file_handling.py:validate_file()`
- **Impact**: Malicious files can be uploaded
- **Fix**: Verify file MIME type and scan content

### 9. Command Injection (file_handling.py & admin.py)
- **Issue**: `shell=True` with unsanitized input
- **Location**: `app/utils/file_handling.py`, `app/routers/admin.py`
- **Impact**: Arbitrary command execution
- **Fix**: Use subprocess without shell or use proper escaping

### 10. Overly Permissive CORS
- **Issue**: `allow_origins=["*"]`
- **Location**: `app/main.py`
- **Impact**: CSRF attacks possible
- **Fix**: Restrict to specific domains

### 11. Debug Mode in Production
- **Issue**: `DEBUG=True` in .env
- **Location**: `app/core/config.py`, `app/main.py`
- **Impact**: Stack traces exposed, security info leaked
- **Fix**: Set `DEBUG=False` in production

### 12. Rate Limiting Disabled
- **Issue**: `RATE_LIMIT_ENABLED=False`
- **Location**: `app/core/config.py`
- **Impact**: Brute force attacks possible
- **Fix**: Enable and implement rate limiting

### 13. Sensitive Data in Logs
- **Issue**: Logging full request bodies and error details
- **Location**: `app/main.py` middleware
- **Impact**: Passwords, tokens exposed in logs
- **Fix**: Sanitize logs, mask sensitive data

### 14. Exposed Error Messages
- **Issue**: Returning exception messages to clients
- **Location**: Multiple routers
- **Impact**: Information disclosure
- **Fix**: Log errors, return generic messages to clients

### 15. Weak Coupon Validation
- **Issue**: No per-user coupon usage limit enforcement
- **Location**: `app/services/coupon_service.py`
- **Impact**: Coupons can be reused multiple times
- **Fix**: Implement coupon usage tracking per user

### 16. Insecure Payment Callback
- **Issue**: No signature verification on payment callbacks
- **Location**: `app/routers/payments.py:payment_callback()`
- **Impact**: Payment status can be faked
- **Fix**: Implement HMAC signature verification

### 17. PII Storage Without Encryption
- **Issue**: Aadhar, PAN stored in plain text
- **Location**: `app/models/` (User, Passenger)
- **Impact**: Personally identifiable information exposed
- **Fix**: Encrypt sensitive data at rest

### 18. Admin Credentials in Code
- **Issue**: Hardcoded admin username and password
- **Location**: `app/core/config.py`, `scripts/seed_db.py`
- **Impact**: Anyone with source code access can impersonate admin
- **Fix**: Use proper authentication, rotate credentials

### 19. No CSRF Protection
- **Issue**: No CSRF token validation
- **Location**: All state-changing endpoints
- **Impact**: Cross-Site Request Forgery attacks possible
- **Fix**: Implement CSRF token middleware

### 20. Weak Input Validation
- **Issue**: Limited validation on passenger details
- **Location**: `app/schemas/passenger.py`
- **Impact**: Invalid or malicious data can be stored
- **Fix**: Comprehensive input validation and sanitization

## Testing Security

To test these vulnerabilities:

```bash
# Test SQL Injection
curl -X GET "http://localhost:8000/api/trains/search/trains?source=*&destination=*&departure_date=2026-05-15"

# Test IDOR (access other user's booking)
curl -X GET "http://localhost:8000/api/bookings/99?user_id=1"

# Test PNR without auth
curl -X GET "http://localhost:8000/api/pnr/ABC1234567"

# Test Admin endpoints without token
curl -X GET "http://localhost:8000/api/admin/stats"

# Test brute force (no rate limiting)
for i in {1..100}; do
  curl -X POST http://localhost:8000/api/auth/login \
    -d '{"username":"admin","password":"wrong"}'
done
```

## Security Best Practices

### For Development
1. Use IDE security plugins
2. Enable dependency vulnerability scanning
3. Use tools like `bandit` for Python security issues
4. Regular code reviews
5. Security testing in CI/CD

### For Production
1. Use secrets management (Vault, AWS Secrets Manager)
2. Implement WAF (Web Application Firewall)
3. Enable HTTPS/TLS
4. Implement proper authentication (OAuth, SAML)
5. Database encryption
6. Regular security audits and penetration testing
7. Security monitoring and alerting
8. Incident response plan
9. Data backup and disaster recovery
10. Compliance (GDPR, PCI-DSS, etc.)

## Reporting Security Issues

For actual security issues (not in this demo):
- DO NOT publish on public channels
- Contact security team privately
- Follow responsible disclosure
- Allow time for fixes before public disclosure

---

**Disclaimer**: This application is for educational and authorized security testing only. Unauthorized access to computer systems is illegal.
