---
applyTo: "**/*.py"
---

# PySpice Low-Pass Filter Project

## Project Overview
This project is a template for **audio frequency response and distortion analysis** of filter circuits using **PySpice**. The baseline implementation analyzes passive RC low-pass filter designs across the audio spectrum (10 Hz - 40 kHz), focusing on:
- Frequency response magnitude and phase (Bode plots)
- Noise performance across frequency bands
- Template extensible to more complex filter topologies (multi-stage, active filters, etc.)

## Environment & Dependency Management

### Conda-Based Workflow (Primary)
- **Package manager**: Use `conda` or `mamba` exclusively (not bare `pip` or `venv`)
- **Channel priority**: Install from `conda-forge` first; use main channel as fallback
- **Environment source**: All dependencies must be declared in `environment.yml`
- **Critical env vars**: Set before conda/pip operations: `PIP_TIMEOUT=600` and `PIP_RETRIES=2`

### Essential Commands
- Update environment: `conda env update -f environment.yml`
- One-off script execution: `conda run -n <env_name> python script.py`
- Verify environments: `conda info --envs`

### Adding Dependencies
1. Install via conda: `conda install -c conda-forge <package_name>`
2. If unavailable on conda, use `pip install` only within activated environment
3. **Always update `environment.yml`** after adding/removing packages

## PySpice-Specific Patterns

### Circuit Definition Example
Low-pass filter circuits follow this structure:
```python
from PySpice.Spice.Netlist import Circuit

circuit = Circuit('Low-Pass Filter')
circuit.V(1, 'input', 'gnd', 'DC 1@u_V')  # Input voltage source
circuit.R(1, 'input', 'output', '1@u_kΩ')  # Series resistor
circuit.C(1, 'output', 'gnd', '100@u_nF')  # Shunt capacitor
```

### Simulation Patterns
- Create simulator: `simulator = circuit.simulator(temperature=25, nominal_temperature=25)`
- Transient analysis: `simulator.transient(step_time='1@u_ms', end_time='10@u_ms')`
- Access node voltages: `analysis.v('node_name')` returns time-series array
- Unit notation: PySpice uses `@u_` prefix (e.g., `1@u_kΩ`, `100@u_nF`, `5@u_ms`)

### Analysis Output
- Results are numpy array-like objects supporting indexing and mathematical operations
- Time points in analysis: `analysis.time`
- Node data accessed by name: `analysis['v(node_name)']` or `analysis.nodes['node_name']`

## Audio Frequency Response Analysis

### AC Analysis Pattern (Frequency Domain)
For audio frequency response (10 Hz - 40 kHz), use AC analysis:
```python
# Frequency sweep: logarithmic from 10 Hz to 40 kHz, 100 points per decade
simulator = circuit.simulator()
analysis = simulator.ac(start_frequency='10@u_Hz', stop_frequency='40@u_kHz', 
                       number_of_points=50, variation='dec')  # 'dec' = decade logarithmic

# Access frequency and magnitude/phase
frequencies = analysis.frequency  # numpy array in Hz
v_out = analysis['v(output)']     # Complex voltage at output node
magnitude_db = 20 * np.log10(np.abs(v_out))  # Convert to dB
phase_deg = np.angle(v_out, deg=True)       # Phase in degrees
```

### Bode Plot Generation
Standard pattern for magnitude and phase plots:
```python
import matplotlib.pyplot as plt
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))

# Magnitude plot
ax1.semilogx(frequencies, magnitude_db)
ax1.set_ylabel('Magnitude (dB)')
ax1.set_title('Frequency Response')
ax1.grid(True, which='both', alpha=0.3)

# Phase plot
ax2.semilogx(frequencies, phase_deg)
ax2.set_ylabel('Phase (degrees)')
ax2.set_xlabel('Frequency (Hz)')
ax2.grid(True, which='both', alpha=0.3)

plt.tight_layout()
plt.show()
```

### Noise Analysis Pattern
For noise floor across frequency band:
```python
# Noise analysis from 10 Hz to 40 kHz
simulator = circuit.simulator()
analysis = simulator.noise(output_node='output', input_source='V1',
                          start_frequency='10@u_Hz', stop_frequency='40@u_kHz',
                          number_of_points=50, variation='dec')

# Access noise spectral density (V/√Hz)
frequencies = analysis.frequency
v_noise = analysis['v(output)']  # Noise spectral density
# Plot noise floor: semilog scale with frequency

# Total integrated noise across band
total_noise = np.sqrt(np.trapz(v_noise**2, x=frequencies))
```

### Key Audio Spectrum Divisions
- **Low frequency (10-100 Hz)**: Bass, subwoofer range
- **Midrange (100 Hz - 10 kHz)**: Speech, percussion fundamentals
- **High frequency (10-40 kHz)**: Treble, extended range, ultrasonic

## Development Workflow
- Assume active conda environment for all terminal commands
- Python version: Check `environment.yml` for pinned version compatibility
- Code style: Follow PEP 8
- Testing: Use pytest if test suite exists
- Iteration: PySpice simulations may require parameter tuning; test with small time steps first
- **Audio-specific workflow**: Start with AC analysis for frequency response, then add noise analysis for complete characterization

## RC Filter Design Parameters (Audio Context)
Typical RC low-pass filter parameters for audio:
- **Cutoff frequency (-3dB point)**: For audio, often 20 kHz (Nyquist for 44.1 kHz audio), or content-dependent
- **Resistor values**: 1 kΩ - 100 kΩ (typical for audio signal chains; higher R reduces power, increases noise)
- **Capacitor values**: 1 nF - 100 nF (calculated from fc = 1/(2πRC))
- **Example**: R=10kΩ, C=1.6nF gives fc ≈ 10 kHz (suitable for rolled-off high-frequency prefilter)
- **Filter order**: Single RC stage = 1st order (-20 dB/decade); cascade for steeper slopes

## Common Integration Points
- **SPICE backend**: PySpice wraps ngspice/CircuitSim simulators
- **Numerical analysis**: Results are numpy-compatible; chain with scipy/numpy operations
- **Visualization**: matplotlib standard for frequency response and transient plots
- **Parameter sweeps**: Modify circuit values and re-simulate for sensitivity analysis

## Project Structure (Expandable)
When source files are added, expected patterns:
- Python scripts: Root level or `src/` subdirectory
- Tests: `tests/` directory with pytest compatibility
- Data/outputs: Separate from source (e.g., `outputs/`, `results/`)
- Configuration: `environment.yml` is source of truth for reproducibility

