# Dictionary — `app` schema (OLTP)

One entry per table of the transactional schema. Template per table:

```
### app.<table>
- Purpose:
- Bitemporal?:  yes/no   (if yes: valid_time + transaction_time)
- PII?:         sensitive columns and their treatment (omit/mask/hash)
- Tenant-scoped (RLS)?:  yes/no
- Columns:  name — type — meaning
```
