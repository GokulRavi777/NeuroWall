# Fix: psycopg2-binary Installation Issue

## Problem
Error: `no matching distribution found for psycopg2-binary`

This is common on Windows, especially with Python 3.11+.

## Solutions (Try in Order)

### Solution 1: Update pip and install build tools

```cmd
# Update pip first
python -m pip install --upgrade pip

# Install Microsoft C++ Build Tools (if not installed)
# Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Then try installing again
pip install -r requirements.txt
```

### Solution 2: Install psycopg2-binary separately first

```cmd
# Install psycopg2-binary with specific version
pip install psycopg2-binary==2.9.9

# If that fails, try without version
pip install psycopg2-binary

# Then install rest of requirements
pip install -r requirements.txt
```

### Solution 3: Use psycopg (version 3) instead

If psycopg2-binary doesn't work, we can use the newer psycopg3:

**Step 1: Update requirements.txt**
Replace `psycopg2-binary==2.9.9` with:
```
psycopg[binary]==3.1.18
```

**Step 2: Update database.py**
Change the connection string format in `backend/app/database.py`:

```python
# Old (psycopg2):
DATABASE_URL = "postgresql://user:pass@host/db"

# New (psycopg3):
DATABASE_URL = "postgresql+psycopg://user:pass@host/db"
```

### Solution 4: Use pre-compiled wheel

```cmd
# Download wheel file manually
pip install --only-binary :all: psycopg2-binary
```

### Solution 5: Install from source (requires build tools)

```cmd
# Install build dependencies
pip install wheel setuptools

# Install psycopg2 (not binary, will compile)
pip install psycopg2
```

## Quick Fix Command

Try this first:

```cmd
python -m pip install --upgrade pip setuptools wheel
pip install psycopg2-binary
pip install -r requirements.txt
```

## Alternative: Use Docker (Easiest)

If installation continues to fail, use Docker instead:

```cmd
docker-compose up -d
```

Docker handles all dependencies automatically.

## Check Your Python Version

```cmd
python --version
```

- Python 3.9-3.10: psycopg2-binary should work
- Python 3.11+: May need build tools or use psycopg3
- Python 3.12+: Use psycopg3 or ensure build tools installed

## Recommended: Use Docker

The easiest solution is to use Docker, which handles all dependencies:

```cmd
docker-compose up -d
```

No manual installation needed!


