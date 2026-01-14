#!/bin/bash

# Configuration
ENV_NAME="nitowarden"
PYTHON_VERSION="3.11"
REQUIREMENTS_FILE="requirements.txt"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}--- Nitowarden Launcher ---${NC}"

# Check if conda is installed
if ! command -v conda &> /dev/null
then
    echo "Error: 'conda' not found. Please ensure Anaconda or Miniconda is installed and in your PATH."
    exit 1
fi

# Need to hook into conda shell functions
# This path might vary, but 'conda shell.bash hook' usually returns the right setup code
eval "$(conda shell.bash hook)"

# Check if environment exists
if conda env list | awk '{print $1}' | grep -q "^$ENV_NAME$"; then
    echo -e "${GREEN}Environment '$ENV_NAME' found.${NC}"
else
    echo -e "${BLUE}Environment '$ENV_NAME' not found. Creating it...${NC}"
    conda create -n "$ENV_NAME" python="$PYTHON_VERSION" -y
    
    echo -e "${BLUE}Installing dependencies from $REQUIREMENTS_FILE...${NC}"
    conda activate "$ENV_NAME"
    
    # Check if pip is installed (usually is with python, but good to be safe)
    if ! command -v pip &> /dev/null; then
        conda install pip -y
    fi
    
    pip install -r "$REQUIREMENTS_FILE"
    
    echo -e "${GREEN}Setup complete.${NC}"
fi

# Activate environment and run
echo -e "${BLUE}Activating environment and starting application...${NC}"
conda activate "$ENV_NAME"
python main.py
