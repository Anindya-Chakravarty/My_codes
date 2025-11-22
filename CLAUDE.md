# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a MetaTrader5 (MT5) trading automation and analytics project with three main components:

1. **MT5 Automation Scripts** - Python scripts for automated MT5 demo account creation
2. **Trading Dashboard Backend** - Flask API that connects to MT5 and provides trading data
3. **Trading Dashboard Frontend** - React-based visualization dashboard (in development)
4. **Standalone Utilities** - Simple calculator and data transfer scripts

## Architecture

### Backend (Flask + MetaTrader5)
The trading dashboard backend ([trading-dashboard-backend/app.py](trading-dashboard-backend/app.py)) is a Flask REST API that:
- Connects to MetaTrader5 platform using the MetaTrader5 Python package
- Authenticates with MT5 account credentials (login, password, server)
- Exposes two main endpoints:
  - `/api/trading-data` - Returns weekly trading statistics grouped by day (profit, loss, trades, win rate)
  - `/api/trades` - Returns recent trades from the last 24 hours
- Processes trading history using pandas DataFrames
- Runs on port 5000 with CORS enabled for cross-origin requests

### MT5 Automation
Two implementations for creating MT5 demo accounts:

1. **Data_Transfer.py** - Advanced implementation with:
   - Excel file integration for batch account creation
   - Class-based architecture (MT5DemoAccountCreator)
   - Logging system writing to `mt5_account_creation.log`
   - Data validation for required columns: FirstName, LastName, Email, Phone, Country, Password
   - Random detail generation (city, address, postal code)
   - WebDriver management using webdriver-manager

2. **MT5_Automation/Account_creation.py** - Simpler implementation with:
   - Direct function-based approach
   - Hardcoded XPath selectors for MT5 web terminal
   - Targets https://web.metatrader.app/terminal

### Frontend (React - In Development)
Located in [trading-dashboard/](trading-dashboard/) directory - appears to be in early setup phase with node_modules but no source files yet.

### Jupyter Notebook
[Python MT5.ipynb](Python MT5.ipynb) contains exploratory code and examples for:
- MT5 initialization and login
- Account information retrieval
- Symbol specifications and pricing
- OHLC data fetching
- Order and position management
- Placing and closing trades programmatically

## Python Environment Setup

The project uses Python 3.7+ with multiple virtual environments:
- `.venv/` - Main project virtual environment
- `venv/` - Alternative virtual environment
- `myenv/` - Legacy virtual environment (Python 3.7)
- `trading-dashboard-backend/venv/` - Backend-specific virtual environment (Python 3.12)

### Key Python Dependencies
- **MetaTrader5** - MT5 platform integration
- **pandas** - Data processing and analysis
- **Flask** - Backend API framework
- **flask-cors** - Cross-origin resource sharing
- **selenium** - Web automation for account creation
- **webdriver-manager** - Automatic ChromeDriver management
- **openpyxl** - Excel file reading (for Data_Transfer.py)
- **plotly** - Data visualization (in Jupyter notebook)

## Common Commands

### Backend Development

```bash
# Activate virtual environment
cd trading-dashboard-backend
source venv/bin/activate  # On macOS/Linux
# or: venv\Scripts\activate  # On Windows

# Install dependencies (if requirements.txt exists)
pip install Flask flask-cors MetaTrader5 pandas

# Run the Flask backend
python app.py
# Server will run on http://localhost:5000
```

### MT5 Account Automation

```bash
# For simple account creation
cd MT5_Automation
python Account_creation.py

# For batch account creation from Excel
python Data_Transfer.py
# Requires user_data.xlsx with columns: FirstName, LastName, Email, Phone, Country, Password
```

### Jupyter Notebook

```bash
# Launch Jupyter
jupyter notebook "Python MT5.ipynb"
```

## Important Configuration Notes

### MT5 Credentials
The backend requires MT5 account credentials in [trading-dashboard-backend/app.py](trading-dashboard-backend/app.py:11-14):
```python
MT5_LOGIN = 12345678  # Your MT5 account number
MT5_PASSWORD = "your_password"  # Your MT5 password
MT5_SERVER = "your_broker_server"  # Your broker's server name
```

**IMPORTANT**: These credentials are currently placeholder values and must be updated before running the backend.

### Web Automation
The account creation scripts use Selenium WebDriver with Chrome. The XPath selectors in the automation scripts are brittle and may break if MT5's web interface changes.

## Project Structure

```
.
├── Calculator.py                    # Simple tkinter calculator GUI
├── Data_Transfer.py                 # Advanced MT5 account creation with Excel integration
├── MT5_Automation/
│   └── Account_creation.py         # Simple MT5 account creation script
├── trading-dashboard-backend/
│   ├── app.py                      # Flask REST API for MT5 data
│   └── venv/                       # Backend Python virtual environment
├── trading-dashboard/              # React frontend (in development)
│   └── node_modules/               # Node dependencies
└── Python MT5.ipynb                # Jupyter notebook with MT5 examples
```

## Development Workflow

1. **Backend Development**: Modify [trading-dashboard-backend/app.py](trading-dashboard-backend/app.py) to add new endpoints or change data processing logic
2. **MT5 Integration**: Use the Jupyter notebook to experiment with MT5 API calls before implementing in production code
3. **Automation Scripts**: Update Excel file path and column mappings in Data_Transfer.py for batch operations

## Known Limitations

- No test suite exists for any component
- MT5 credentials are hardcoded in source files (should use environment variables)
- Frontend dashboard is not yet implemented
- Selenium automation uses brittle XPath selectors
- No error recovery mechanism if MT5 connection fails mid-operation
- Logging configuration in Data_Transfer.py writes to file only, no console output
