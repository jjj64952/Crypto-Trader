# GMX Paper Trader - XRP/USD

A paper trading simulator for GMX perpetuals on the XRP/USD pair. Simulate investing with configurable strategies, leverage scenarios, and comprehensive performance tracking.

## Features

- **Live Price Feed**: Real-time XRP/USD prices from GMX on Arbitrum (with fallback to CoinGecko)
- **Multiple Strategies**: MA Crossover, Momentum, RSI, and Breakout strategies
- **Leverage Scenarios**: Compare performance across different leverage levels (1x, 2x, 5x, 10x, etc.)
- **Paper Trading**: Simulate $1,000 initial capital with realistic GMX trading fees and gas costs
- **Performance Tracking**: Equity curves, drawdown charts, win rate, Sharpe ratio, and more
- **Trade History**: Complete log of all simulated trades with fees breakdown

## Project Structure

```
├── backend/                 # FastAPI Python backend
│   ├── app/
│   │   ├── clients/        # GMX contract client
│   │   ├── routes/         # API endpoints
│   │   ├── schemas/        # Pydantic models
│   │   ├── services/       # Business logic
│   │   ├── strategies/     # Trading strategy implementations
│   │   └── repositories/   # Data access layer
│   └── tests/              # Pytest tests
│
└── frontend/               # Next.js React frontend
    └── src/
        ├── app/            # Next.js pages
        ├── components/     # React components
        ├── hooks/          # Custom React hooks
        └── lib/            # API client & utilities
```

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment config
cp env.sample .env

# Start the server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The app will be available at http://localhost:3000

## Configuration

Environment variables (see `backend/env.sample`):

| Variable | Description | Default |
|----------|-------------|---------|
| `ARBITRUM_RPC_URL` | Arbitrum RPC endpoint | Public RPC |
| `DEFAULT_CAPITAL` | Initial paper trading capital | $1,000 |
| `MAX_LEVERAGE` | Maximum allowed leverage | 50x |
| `SIMULATED_GAS_FEE_OPEN` | Gas fee for opening positions | $1.50 |
| `SIMULATED_GAS_FEE_CLOSE` | Gas fee for closing positions | $1.50 |
| `GMX_POSITION_FEE_BPS` | GMX position fee (basis points) | 10 (0.1%) |

## Trading Strategies

### MA Crossover
Trades based on moving average crossovers:
- **Long**: Fast MA crosses above Slow MA
- **Short**: Fast MA crosses below Slow MA

Parameters: `fast_period`, `slow_period`, `signal_threshold`

### Momentum
Trades based on price rate of change:
- **Long**: Momentum > upper threshold
- **Short**: Momentum < lower threshold

Parameters: `lookback_period`, `upper_threshold`, `lower_threshold`

### RSI (Relative Strength Index)
Trades based on overbought/oversold conditions:
- **Long**: RSI < oversold level
- **Short**: RSI > overbought level

Parameters: `period`, `overbought`, `oversold`

### Breakout
Trades based on price breaking out of a range:
- **Long**: Price breaks above recent high
- **Short**: Price breaks below recent low

Parameters: `lookback_period`, `breakout_threshold`

## Fee Simulation

The simulator accurately models GMX trading costs:

- **Position Fee**: 0.1% of position size (entry + exit)
- **Gas Fees**: Configurable, default $1.50-$3.00 per transaction
- **Liquidation**: Positions liquidated when losses exceed ~95% of collateral

## API Endpoints

### Prices
- `GET /api/prices/current` - Current XRP/USD price
- `GET /api/prices/history` - Historical price data
- `GET /api/prices/stream` - SSE price stream

### Strategies
- `GET /api/strategies` - List all strategies
- `POST /api/strategies` - Create new strategy
- `PATCH /api/strategies/{id}` - Update strategy
- `DELETE /api/strategies/{id}` - Delete strategy

### Scenarios
- `GET /api/scenarios` - List all scenarios
- `POST /api/scenarios` - Create scenario
- `POST /api/scenarios/{id}/start` - Start running scenario
- `POST /api/scenarios/{id}/stop` - Stop scenario
- `POST /api/scenarios/clone-with-leverage` - Create multiple leverage scenarios

### Portfolio
- `GET /api/portfolio/metrics/{scenario_id}` - Get performance metrics
- `GET /api/portfolio/performance/{scenario_id}` - Get equity curve + metrics
- `GET /api/portfolio/compare` - Compare multiple scenarios
- `GET /api/portfolio/trades` - Get trade history

## Development

### Running Tests

```bash
cd backend
pytest
```

### Tech Stack

**Backend:**
- FastAPI (async Python web framework)
- SQLAlchemy (async ORM)
- Web3.py (Ethereum/Arbitrum interaction)
- Pydantic (data validation)

**Frontend:**
- Next.js 14 (React framework)
- TanStack Query (data fetching)
- Recharts (charting)
- Tailwind CSS (styling)
- TypeScript

## License

MIT



