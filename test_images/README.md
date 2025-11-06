# Test Images for ANPR System

## Good images for testing:
1. **Clear, frontal view** of vehicle license plates
2. **High contrast** between plate text and background
3. **Good lighting** - avoid shadows or glare
4. **Reasonable size** - plate should be clearly visible
5. **Standard formats** - rectangular license plates work best

## Image requirements:
- **Format**: JPG, PNG, JPEG
- **Resolution**: At least 640x480 recommended
- **Plate visibility**: Text should be readable by human eye
- **Angle**: Frontal or slightly angled (not side view)

## Common issues that cause "No License Plates Detected":
- Blurry or low-resolution images
- License plates too small in the image
- Severe angles or distortion
- Poor lighting conditions
- Non-standard plate formats
- Plates partially obscured

## To test the system:
1. Use a clear photo of a car with visible license plate
2. Make sure the plate text is readable
3. Ensure good contrast and lighting
4. Try different images if first one doesn't work

The system uses YOLOv8 for detection and EasyOCR for text recognition, so it works best with clear, standard license plates.