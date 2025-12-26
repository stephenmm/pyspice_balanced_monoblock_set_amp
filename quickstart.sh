#!/bin/bash
# Quick Start Script for PySpice Audio Filter Analysis
# Usage: source quickstart.sh

set -e

echo "================================"
echo "PySpice Audio Filter - Quick Start"
echo "================================"
echo ""

# Check if conda is available
if ! command -v conda &> /dev/null; then
    echo "Error: Conda not found. Please install Miniconda or Anaconda."
    exit 1
fi

echo "1. Creating conda environment..."
conda env create -f environment.yml --yes

echo ""
echo "2. Environment created! Activating..."
echo "   Run this command to activate:"
echo ""
echo "   conda activate pyspice-audio-filter"
echo ""

echo "3. After activation, try these commands:"
echo ""
echo "   # Default analysis (10 kHz filter)"
echo "   python filter_analysis.py --output-dir results/"
echo ""
echo "   # Bass filter analysis"
echo "   python filter_analysis.py --config bass --output-dir results/"
echo ""
echo "   # All filters at once"
echo "   for config in default bass midrange treble; do"
echo "     python filter_analysis.py --config \$config --output-dir results/\$config"
echo "   done"
echo ""
echo "   # Run tests"
echo "   pytest tests/ -v"
echo ""
echo "4. Output files will be saved in results/ directory"
echo "   - *_bode.png: Frequency response plots"
echo "   - *_noise.png: Noise spectral density"
echo "   - *_results.json: Raw data and metrics"
echo ""
echo "Setup complete! 🎉"
