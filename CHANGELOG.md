# Changelog

## 1.13.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.12.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.11.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.10.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.9.1 — work-in-progress checkpoint

- Added multi-named SMS OTP template management with CRUD operations
- Added template listing endpoint `GET /api/auth/sms/otp/templates`
- Added `template_id` field to `SMSOTPTemplate` model for named template support
- Backward compatible: existing code using default template continues to work
- Added 7 new tests for multi-template management
- Improved code safety: using `secrets.randbelow` for OTP code generation

## 1.9.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.8.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.7.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.6.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.5.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.4.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.3.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.2.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.1.0 — 2026-11-05

### Added
- **SMS OTP newline support for WebOTP API compliance** (`sms-otp-newlines`)
  - Template validation now accepts literal newlines (`\n`) and `\r\n` sequences
  - Templates must contain at least one newline to conform to WebOTP specification
  - New endpoints: `POST /api/auth/sms/otp/template`, `GET /api/auth/sms/otp/template`, `POST /api/auth/sms/otp/send`
  - Default template includes newlines and `{{code}}` placeholder
  - 7 comprehensive tests covering template validation, newline handling, and OTP sending

### Fixed
- N/A (first feature implementation)

## 1.0.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.
