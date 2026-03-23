# Digital Twin System - Demo

A dual digital twin architecture for building energy management with anomaly detection.

## Architecture

```
┌──────────────────┐
│ Weather, Tariff, │
│    Schedules     │
└────────┬─────────┘
         │
    ┌────┴────┐
    │         │
┌───▼───┐ ┌──▼────┐
│ DTABM │ │DTActual│
│(Model)│ │ (Data) │
└───┬───┘ └──┬────┘
    │         │
    └────┬────┘
         │
    ┌────▼─────┐
    │Residuals │
    │ Analysis │
    └────┬─────┘
         │
    ┌────▼─────┐
    │NRE/NRA   │
    │Detection │
    └────┬─────┘
         │
    ┌────▼─────┐
    │  Audit & │
    │ Reports  │
    └──────────┘
```

## Components

- **DTABM (Digital Twin Agent-Based Model)**: Baseline calibrated EnergyPlus model
- **DTActual**: Measured/actual building telemetry data
- **Orchestrator**: Python master script that coordinates both twins
- **NRE/NRA System**: Non-Routine Event detection and adjustment management
- **Audit Layer**: JSON-based logging of all adjustments

## Quick Start (Mac M4)

### Prerequisites

- Docker Desktop for Mac (installed ✓)
- Python 3.11+ (for local development)
- EnergyPlus 25.1.0 (you have this ✓)

### Setup

1. **Clone/Copy this project to your Mac:**
   ```bash
   # Suggested location
   mkdir -p ~/Documents/digital-twin-project
   cp -r digital-twin-demo/* ~/Documents/digital-twin-project/
   cd ~/Documents/digital-twin-project
   ```

2. **Build and run with Docker:**
   ```bash
   docker-compose build
   docker-compose up
   ```

3. **View results:**
   - All files visible in Finder: `~/Documents/digital-twin-project/data/outputs/`
   - Audit logs: `~/Documents/digital-twin-project/audit/nra_library.json`

### For Demo (Without Docker)

If you want to run locally without Docker:

```bash
# Install dependencies
pip install -r docker/requirements.txt

# Run orchestrator
python orchestrator/master.py
```

## Project Structure

```
digital-twin-project/
├── docker-compose.yml       # Docker orchestration
├── docker/
│   ├── Dockerfile          # Container definition
│   └── requirements.txt    # Python dependencies
├── orchestrator/
│   ├── master.py          # Main orchestration loop
│   ├── nre_detector.py    # Anomaly detection (TODO)
│   └── nra_manager.py     # Adjustment management (TODO)
├── models/
│   └── DTABM.fmu          # FMU model (future)
├── data/
│   ├── inputs/            # Weather, schedules, tariffs
│   ├── telemetry/         # BMS sensor data (DTActual)
│   └── outputs/           # Simulation results ← VISIBLE IN FINDER
└── audit/
    └── nra_library.json   # Approved adjustments ← VISIBLE IN FINDER
```

## Current Status (Demo Phase)

✅ **Working:**
- Docker setup with visible file outputs
- Basic orchestration loop
- Mock DTABM simulation
- Mock DTActual data
- Residual computation
- Simple anomaly detection
- NRE proposal system
- JSON audit logging

🚧 **TODO (Production Phase):**
- [ ] Real EnergyPlus MCP integration
- [ ] Generate FMU from EnergyPlus 9.4
- [ ] Replace mock data with real telemetry
- [ ] Advanced anomaly detection (ML-based)
- [ ] Dashboard visualization
- [ ] NRA approval workflow UI

## Integration Points

### Connecting Your EnergyPlus MCP

In `orchestrator/master.py`, replace the `run_dtabm()` method:

```python
def run_dtabm(self, inputs: Dict) -> Dict:
    # Current: mock simulation
    # Replace with:
    import requests
    response = requests.post(
        'http://energyplus-mcp:8000/simulate',
        json=inputs
    )
    return response.json()
```

### Adding Real Telemetry (DTActual)

In `orchestrator/master.py`, replace the `get_dtactual()` method:

```python
def get_dtactual(self, timestep: datetime) -> Dict:
    # Current: mock data
    # Replace with:
    # - CSV file: pd.read_csv('telemetry.csv')
    # - Database: query InfluxDB/PostgreSQL
    # - Live: MQTT subscription or BACnet
```

## Viewing Results

All outputs are automatically saved to `data/outputs/`:

1. **JSON format** (detailed): `simulation_results.json`
2. **CSV format** (spreadsheet): `simulation_results.csv`
3. **NRA audit log**: `audit/nra_library.json`

Open in Finder: Press `Cmd+Space`, type "Finder", navigate to your project folder.

## Development Workflow

1. **Make changes** to Python files in VS Code
2. **Rebuild** (if needed): `docker-compose build`
3. **Run**: `docker-compose up`
4. **Check outputs** in Finder: `data/outputs/`
5. **Iterate**

## Next Steps

### For Your Demo:
1. Customize the mock data to match your building
2. Add visualization script (matplotlib/plotly)
3. Create sample anomaly scenarios
4. Prepare presentation showing DTABM vs DTActual

### For Production:
1. Install EnergyPlus 9.4 alongside v25
2. Generate DTABM.fmu using EnergyPlusToFMU
3. Integrate real telemetry sources
4. Deploy to cloud (AWS/Azure/GCP)

## Troubleshooting

### Docker Issues on M4 Mac
If you get platform warnings:
```bash
docker-compose build --platform linux/amd64
```

### Files Not Visible
Check volume mounts in `docker-compose.yml`:
```yaml
volumes:
  - ./data:/app/data  # Should map to your local data/ folder
```

### Port Conflicts
If port 8000 is taken, edit `docker-compose.yml`:
```yaml
ports:
  - "8001:8000"  # Use different external port
```

## Resources

- [FMI Standard](https://fmi-standard.org/)
- [EnergyPlus Documentation](https://energyplus.net/)
- [EnergyPlusToFMU](https://simulationresearch.lbl.gov/fmu/EnergyPlus/export/index.html)
- [FMPy Library](https://github.com/CATIA-Systems/FMPy)

## License

[Your License Here]

## Contact

[Your Contact Info]
