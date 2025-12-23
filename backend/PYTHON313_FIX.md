# Python 3.13 Installation Fix

## Issue
You're using Python 3.13.5, and `psycopg2-binary` doesn't have pre-built wheels for Python 3.13 yet.

## Solution Applied
I've updated the project to use `psycopg` (version 3) instead, which supports Python 3.13.

## What Changed

1. **requirements.txt**: Changed from `psycopg2-binary` to `psycopg[binary]`
2. **database.py**: Updated to automatically use psycopg3 driver

## Now Install Dependencies

```cmd
cd D:\neurowall\backend
pip install -r requirements.txt
```

This should now work with Python 3.13!

## Alternative: Use Python 3.11 or 3.12

If you prefer to use psycopg2-binary, you can:

1. Install Python 3.11 or 3.12
2. Create a virtual environment with that version
3. Use the original requirements.txt (I can revert if needed)

## Verify Installation

After installing, verify:

```cmd
python -c "import psycopg; print('psycopg3 installed successfully')"
```

## Database Connection

The connection string format is now:
- `postgresql+psycopg://user:pass@host/db` (psycopg3)
- Or `postgresql://user:pass@host/db` (auto-converted)

Both formats work with the updated code.


