# Syngovia Brain Processing Automation

This project automates brain processing tasks in Syngovia using Python-based macros. It includes automated workflows for:

- Brain Function (BF)
- Brain Tractography (BT) 
- Brain Connectivity (BC)
- Brain Spectrum (BS)
- Brain MIP

## Features

- Automated image recognition and mouse control
- Fallback to coordinate-based actions when images not found
- Success logging and step tracking
- Error handling and retry mechanisms

## Files

- `syn_brain.py`: Main brain processing automation script
- `emr_login.py`: EMR system login automation
- `syn_torso.py`: Torso processing automation
- `syn_export.py`: Export automation
- `syn_login.py`: Syngovia login automation

## Requirements

- Python 3.7+
- PyAutoGUI
- OpenCV
- Numpy
- Pillow

## Usage

1. Ensure all required Python packages are installed
2. Place reference images in the `ref_images` folder
3. Run the desired script:

```bash
python syn_brain.py  # For brain processing
python syn_torso.py  # For torso processing
python syn_export.py # For export
```

## Notes

- The macro uses image recognition to find and click UI elements
- If image recognition fails, it falls back to coordinate-based clicking
- Success logs can be enabled/disabled via the `ENABLE_SUCCESS_LOG` variable