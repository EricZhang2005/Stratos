#!/usr/bin/env bash
set -euo pipefail

mkdir -p webull_engine/{configs,universe,adapters,core,data,exec,risk,signals,news,fundamentals,analytics,backtest,app/routers,app/web,scripts,tests}

# touch root files
touch webull_engine/{README.md,pyproject.toml,requirements.txt,.env.example}

# config + universe
touch webull_engine/configs/{engine.yaml,strategies.yaml,scoring.yaml}
touch webull_engine/universe/industries.yaml

# adapters
touch webull_engine/adapters/{__init__.py,broker_base.py,webull_adapter.py,webull_fundamentals.py}

# core
touch webull_engine/core/{__init__.py,events.py,models.py,clock.py,logger.py,utils.py}

# data
touch webull_engine/data/{__init__.py,bar_builder.py,data_store.py,stream_sim.py}

# exec
touch webull_engine/exec/{__init__.py,portfolio.py,order_router.py}

# risk
touch webull_engine/risk/{__init__.py,limits.py}

# signals
touch webull_engine/signals/{__init__.py,base.py,orb.py,vwap.py,momentum.py}

# news
touch webull_engine/news/{__init__.py,sentiment.py,providers.py}

# fundamentals
touch webull_engine/fundamentals/{__init__.py,analyzer.py}

# analytics
touch webull_engine/analytics/{__init__.py,industry_scoring.py}

# backtest
touch webull_engine/backtest/{__init__.py,engine.py,metrics.py,report.py}

# app
touch webull_engine/app/main.py
touch webull_engine/app/routers/{control.py,insights.py}
touch webull_engine/app/web/{index.html,app.js,styles.css}

# scripts
touch webull_engine/scripts/{run_server.sh,run_backtest.sh}

# tests
touch webull_engine/tests/{test_sizing.py,test_limits.py}