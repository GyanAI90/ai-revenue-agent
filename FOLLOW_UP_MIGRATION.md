# Follow-up schema migration

Run once against the existing PostgreSQL database:

```sql
ALTER TABLE follow_up_messages
ADD COLUMN IF NOT EXISTS sent_at TIMESTAMP NULL;
```

Verify:

```sql
SELECT id, lead_id, status, created_at, sent_at
FROM follow_up_messages
ORDER BY id DESC;
```

Existing generated/approved/sent/replied records are preserved.
