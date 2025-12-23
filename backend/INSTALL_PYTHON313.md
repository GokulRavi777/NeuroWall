# Python 3.13 Installation Guide

## Issue Fixed
Pandas was trying to build from source, which requires build tools. Since the ML engine only uses `numpy`, I've removed `pandas` and `scipy` from requirements.

## Updated Requirements

✅ **numpy** - Updated to 2.0+ (supports Python 3.13)
❌ **pandas** - Removed (not used)
❌ **scipy** - Removed (not used)

## Installation Steps

### Step 1: Update pip
```cmd
python -m pip install --upgrade pip setuptools wheel
```

### Step 2: Install requirements
```cmd
cd D:\neurowall\backend
pip install -r requirements.txt
```

### Step 3: Verify installation
```cmd
python -c "import numpy; print('numpy version:', numpy.__version__)"
python -c "from ml.anomaly_detector import AnomalyDetector; print('ML engine OK')"
```

## If numpy still fails

### Option 1: Install numpy separately first
```cmd
pip install numpy
pip install -r requirements.txt
```

### Option 2: Use pre-release version
```cmd
pip install --pre numpy
```

### Option 3: Use Docker (Recommended)
Docker handles all dependencies automatically:
```cmd
docker-compose up -d
```

## What Changed

**Before:**
- numpy==1.26.2 (might not have Python 3.13 wheels)
- pandas==2.1.3 (requires build tools)
- scipy==1.11.4 (requires build tools)

**After:**
- numpy>=2.0.0 (has Python 3.13 support)
- pandas removed (not used)
- scipy removed (not used)

## ML Engine Uses Only numpy

The `ml/anomaly_detector.py` only imports:
- `numpy` - for statistical calculations (mean, variance, std dev)

No pandas or scipy needed!

## Alternative: Use Python 3.11 or 3.12

If you continue having issues, you can:
1. Install Python 3.11 or 3.12
2. Create virtual environment with that version
3. Use original requirements.txt

But the updated version should work with Python 3.13 now!


