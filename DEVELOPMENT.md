# Development Guide

This guide explains how to extend and modify the PySpice audio filter analysis template.

## Architecture

### Core Components

```
filter_analysis.py          # Main analysis module
├── FilterConfig            # Configuration dataclass
├── create_filter_circuit() # Circuit builder
├── run_ac_analysis()       # Frequency domain analysis
├── run_noise_analysis()    # Noise characterization
├── calculate_filter_metrics() # Performance metrics
└── plot_*()                # Visualization functions
```

### Data Flow

```
FilterConfig → create_filter_circuit() → Circuit
                                            ↓
                                    Simulator
                                      ↙     ↘
                            AC Analysis   Noise Analysis
                                ↓              ↓
                          Frequency Data   Noise Data
                                ↓              ↓
                          Metrics/Plots ←────┴────→ Results JSON
```

## Extending with New Analysis Types

### Add Transient Analysis (Step Response)

```python
def run_transient_analysis(circuit: Circuit, end_time_s: float = 1e-3):
    """Analyze time-domain step response."""
    simulator = circuit.simulator(temperature=25, nominal_temperature=25)
    analysis = simulator.transient(step_time='1@u_us', end_time=f'{end_time_s}@u_s')
    
    time = np.array(analysis.time)
    v_out = np.array(analysis['v(output)'])
    
    return time, v_out

# Usage in analyze_filter():
def analyze_filter(config, output_dir=None, plot=True):
    # ... existing code ...
    
    # Add step response
    time, v_step = run_transient_analysis(circuit)
    # Calculate rise time, settling time, etc.
```

### Add Parametric Sweep (Vary R or C)

```python
def sweep_resistance(circuit_template, r_values, config):
    """Analyze filter across range of resistance values."""
    results = {}
    
    for r in r_values:
        config.resistance_ohm = r
        circuit = create_filter_circuit(config)
        frequencies, mag, phase = run_ac_analysis(circuit)
        results[r] = {
            'frequencies': frequencies,
            'magnitude': mag,
            'phase': phase
        }
    
    return results

# Usage:
r_range = np.logspace(3, 5, 21)  # 1kΩ to 100kΩ
sweep_results = sweep_resistance(circuit_template, r_range, config)
```

### Add Monte Carlo Tolerance Analysis

```python
def monte_carlo_analysis(config, num_runs=100, tolerance_percent=5):
    """Analyze filter with component tolerances."""
    results = {'magnitudes': [], 'phases': []}
    
    for _ in range(num_runs):
        # Add random tolerance to components
        r_varied = config.resistance_ohm * (1 + np.random.normal(0, tolerance_percent/100))
        c_varied = config.capacitance_farad * (1 + np.random.normal(0, tolerance_percent/100))
        
        varied_config = FilterConfig(
            name=config.name,
            resistance_ohm=r_varied,
            capacitance_farad=c_varied
        )
        
        circuit = create_filter_circuit(varied_config)
        freq, mag, phase = run_ac_analysis(circuit)
        
        results['magnitudes'].append(mag)
        results['phases'].append(phase)
    
    return freq, np.array(results['magnitudes']), np.array(results['phases'])
```

## Extending Filter Topologies

### Single-Stage RC (Current)
```
Input ──[R]──┬── Output
             C
             │
            GND
```

### Multi-Stage RC (Cascade)

```python
def create_cascaded_filter_circuit(config: FilterConfig, stages: int = 2) -> Circuit:
    """Create multi-stage RC filter for steeper rolloff."""
    circuit = Circuit(f"RC LPF - {config.name} ({stages} stages)")
    
    circuit.V(1, "input", circuit.gnd, f"{config.input_voltage_v}@u_V ac 1")
    
    for stage in range(stages):
        r_val = f"{config.resistance_ohm}@u_Ω"
        c_val = f"{config.capacitance_farad}@u_F"
        
        input_node = "input" if stage == 0 else f"node_{stage}"
        output_node = "output" if stage == stages - 1 else f"node_{stage + 1}"
        
        circuit.R(stage + 1, input_node, output_node, r_val)
        circuit.C(stage + 1, output_node, circuit.gnd, c_val)
    
    return circuit

# Rolloff increases: -20 dB/decade × stages (e.g., 2 stages = -40 dB/decade)
```

### RLC Filter (Series Inductor)

```python
def create_rlc_filter_circuit(
    config: FilterConfig,
    inductance_henry: float = 1e-6
) -> Circuit:
    """Create RLC filter for sharper response and resonance peak."""
    circuit = Circuit(f"RLC LPF - {config.name}")
    
    circuit.V(1, "input", circuit.gnd, f"{config.input_voltage_v}@u_V ac 1")
    circuit.R(1, "input", "node1", f"{config.resistance_ohm}@u_Ω")
    circuit.L(1, "node1", "output", f"{inductance_henry}@u_H")
    circuit.C(1, "output", circuit.gnd, f"{config.capacitance_farad}@u_F")
    
    return circuit

# Introduces Q factor, resonance, and faster rolloff (-40 dB/decade)
```

### Active Filter (Op-Amp Based)

```python
def create_sallen_key_filter_circuit(
    config: FilterConfig,
    gain: float = 1.0
) -> Circuit:
    """Create Sallen-Key (unity-gain) low-pass filter."""
    circuit = Circuit(f"Sallen-Key LPF - {config.name}")
    
    # Note: Requires op-amp model in SPICE library
    circuit.V(1, "input", circuit.gnd, f"{config.input_voltage_v}@u_V ac 1")
    circuit.V('cc', 'vcc', circuit.gnd, '15@u_V')
    circuit.V('ee', 'vee', circuit.gnd, '-15@u_V')
    
    # Input resistor
    circuit.R(1, "input", "node1", f"{config.resistance_ohm}@u_Ω")
    # Output resistor
    circuit.R(2, "node1", "node2", f"{config.resistance_ohm}@u_Ω")
    # Capacitors to ground
    circuit.C(1, "node1", circuit.gnd, f"{config.capacitance_farad}@u_F")
    circuit.C(2, "node2", circuit.gnd, f"{config.capacitance_farad}@u_F")
    
    # Op-amp (requires subcircuit definition)
    # circuit.X(1, "opamp_model", "node2", circuit.gnd, "vcc", "vee", "output")
    
    return circuit
```

## Testing Extensions

Add tests for new features in `tests/test_filter_analysis.py`:

```python
class TestNewFeatures:
    """Test new analysis capabilities."""
    
    def test_cascaded_filter(self):
        """Test multi-stage filter."""
        config = FilterConfig(name="2-stage", resistance_ohm=10e3, capacitance_farad=1.6e-9)
        circuit = create_cascaded_filter_circuit(config, stages=2)
        
        freq, mag, phase = run_ac_analysis(circuit)
        
        # 2-stage filter should have -40 dB/decade rolloff
        rolloff = (mag[-1] - mag[len(mag)//2]) / np.log10(freq[-1] / freq[len(freq)//2])
        assert -45 < rolloff < -35
    
    def test_monte_carlo(self):
        """Test tolerance analysis."""
        config = FilterConfig(name="Test", resistance_ohm=10e3, capacitance_farad=1.6e-9)
        freq, mags, phases = monte_carlo_analysis(config, num_runs=50)
        
        assert mags.shape == (50, len(freq))
        assert phases.shape == (50, len(freq))
        # All cutoffs should be within ~5% range
        assert np.ptp(np.argmin(np.abs(mags - (mags[:, 0:1] - 3)), axis=1)) < 10
```

## Performance Tips

### Simulation Speed
- **Points per decade**: Lower → faster, but less accurate. Typical: 20-50 (default: 50)
- **Frequency range**: Tighter range → faster. Consider analyzing only relevant band.
- **Parallel execution**: Use `multiprocessing` for sweeps:

```python
from multiprocessing import Pool

def analyze_config(config):
    return analyze_filter(config, plot=False)

configs = [FILTER_CONFIGS[name] for name in ['default', 'bass', 'midrange', 'treble']]
with Pool(4) as p:
    results = p.map(analyze_config, configs)
```

### Memory
- Store frequency responses as float32 instead of float64 if precision allows
- Use sparse matrices for large parameter sweeps
- Delete circuit objects after analysis: `del circuit, simulator`

## Integration with Version Control

Example `.gitignore` entries for development:
```
# Simulation outputs
*.raw
*.log
results/

# IDE artifacts
.vscode/
.idea/

# Cache
__pycache__/
.pytest_cache/
```

## Continuous Integration

Example pytest configuration for GitHub Actions:

```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: conda-incubator/setup-miniconda@v2
        with:
          environment-file: environment.yml
          activate-environment: pyspice-audio-filter
      - run: pytest tests/ -v --cov=filter_analysis
```

## Documentation

When adding features:
1. Update docstrings with examples
2. Add usage to README.md
3. Create example script in `examples/`
4. Update copilot-instructions.md for AI agents

---

For questions, refer to:
- PySpice docs: https://pyspice.fabrice-salvaire.fr/
- ngspice manual: http://ngspice.sourceforge.net/
- Filter design theory: https://www.analog.com/en/design/landing-pages/001/filter-wizard.html
