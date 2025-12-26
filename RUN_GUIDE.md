# Running the PySpice Audio Filter Project

## Environment Setup (One-time)

```bash
# Create conda environment
conda env create -f environment.yml

# macOS only: Install ngspice via homebrew
brew install ngspice
```

## Running Analyses

### Default Configuration (10 kHz filter)
```bash
export DYLD_LIBRARY_PATH=/opt/homebrew/lib:$DYLD_LIBRARY_PATH
conda run -n pyspice-audio-filter python filter_analysis.py --output-dir ~/results/pyspice_low_pass_filter/default
```

### All Predefined Configurations
```bash
export DYLD_LIBRARY_PATH=/opt/homebrew/lib:$DYLD_LIBRARY_PATH
for config in default bass midrange treble; do
  conda run -n pyspice-audio-filter bash -c "export DYLD_LIBRARY_PATH=/opt/homebrew/lib:\$DYLD_LIBRARY_PATH && python filter_analysis.py --config $config --output-dir ~/results/pyspice_low_pass_filter/$config"
done
```

### Run Examples
```bash
export DYLD_LIBRARY_PATH=/opt/homebrew/lib:$DYLD_LIBRARY_PATH
conda run -n pyspice-audio-filter bash -c "export DYLD_LIBRARY_PATH=/opt/homebrew/lib:\$DYLD_LIBRARY_PATH && python example_usage.py"
```

### Run Tests
```bash
export DYLD_LIBRARY_PATH=/opt/homebrew/lib:$DYLD_LIBRARY_PATH
conda run -n pyspice-audio-filter bash -c "export DYLD_LIBRARY_PATH=/opt/homebrew/lib:\$DYLD_LIBRARY_PATH && python -m pytest tests/ -v"
```

## Output Location

All results are saved to:
```
~/results/pyspice_low_pass_filter/
├── default/
│   ├── Standard Audio LPF_bode.png
│   └── Standard Audio LPF_results.json
├── bass/
│   ├── Bass Emphasis_bode.png
│   └── Bass Emphasis_results.json
├── midrange/
│   ├── Midrange Focus_bode.png
│   └── Midrange Focus_results.json
└── treble/
    ├── Extended HF_bode.png
    └── Extended HF_results.json
```

## Verified Results

✅ All 4 predefined configurations run successfully
✅ Bode plots generated with frequency response and phase
✅ JSON results contain metrics and raw data
✅ All 16 tests pass
✅ Example usage script runs without errors

## Key Metrics (Sample Results)

| Filter | Target fc | Measured fc | Error | Gain @ 40 kHz |
|--------|-----------|-------------|-------|---------------|
| Default | 9.9 kHz | 10.0 kHz | 0.93% | -12.4 dB |
| Bass | 5.0 kHz | 5.0 kHz | 1.00% | -18.2 dB |
| Midrange | 22.0 kHz | 22.0 kHz | 0.24% | -7.6 dB |
| Treble | 34.0 kHz | 33.3 kHz | 1.76% | -4.1 dB |

All filters behave as expected with proper attenuation across the audio spectrum.
