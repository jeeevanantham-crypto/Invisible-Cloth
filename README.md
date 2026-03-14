# 🎭 Invisible Cloth - Real-time Invisibility Cloak

A complete OpenCV-based Python application that creates a **Harry Potter-style invisibility cloak effect** by making green-colored clothing completely invisible in real-time!

## ✨ Features

- **Real-time Processing**: 30+ FPS performance
- **Smart Green Detection**: Advanced HSV color space filtering
- **Live Adjustments**: 6 trackbars for fine-tuning color detection
- **Background Capture**: One-button background capture system
- **Visual Feedback**: Multiple windows showing original, mask, and final effect
- **Video Recording**: Save 30-second clips of your invisibility effect
- **Fullscreen Mode**: Immersive viewing experience
- **Production Ready**: Comprehensive error handling and user guidance

## 🎯 How It Works

The invisibility effect uses a sophisticated computer vision pipeline:

1. **Background Capture**: Captures a clean background frame without the person
2. **Color Detection**: Identifies green-colored clothing using HSV color space
3. **Noise Removal**: Applies morphological operations (erosion/dilation) to clean the mask
4. **Edge Smoothing**: Uses Gaussian blur for realistic transitions
5. **Mask Inversion**: Creates separate masks for foreground and background
6. **Blending**: Combines the person (minus green areas) with the background

## 📋 Requirements

```bash
pip install opencv-python numpy
```

**That's it!** Only 2 dependencies required.

## 🚀 Quick Start

1. **Install dependencies**:
   ```bash
   pip install opencv-python numpy
   ```

2. **Run the script**:
   ```bash
   python invisible_cloth.py
   ```

3. **Capture background**:
   - Move out of the camera frame
   - Press **'B'** to capture a clean background

4. **Wear green clothing**:
   - Put on a green shirt, cloth, or any green fabric
   - Step back into the frame

5. **Enable invisibility**:
   - Press **'T'** to toggle the invisibility effect ON

6. **Fine-tune (optional)**:
   - Adjust the HSV trackbars in the "Green Mask" window for better detection

## ⌨️ Keyboard Controls

| Key | Action |
|-----|--------|
| **B** | Capture background (must be done first) |
| **T** | Toggle invisibility effect ON/OFF |
| **F** | Toggle fullscreen mode |
| **S** | Start/Stop video recording (30 seconds) |
| **Q** | Quit application |

## 🎨 HSV Trackbars

Fine-tune green color detection using these trackbars in the "Green Mask" window:

- **LOW_H**: Lower Hue threshold (default: 40)
- **LOW_S**: Lower Saturation threshold (default: 100)
- **LOW_V**: Lower Value threshold (default: 50)
- **HIGH_H**: Upper Hue threshold (default: 80)
- **HIGH_S**: Upper Saturation threshold (default: 255)
- **HIGH_V**: Upper Value threshold (default: 255)

## 🪟 Windows Display

The application shows 3 windows:

1. **Original**: Raw camera feed with status overlay
2. **Green Mask**: Visualization of green color detection
3. **Invisible Cloth**: Final invisibility effect

## 💡 Tips for Best Results

1. **Lighting**: Use good, even lighting for better color detection
2. **Background**: Capture a clean, static background without movement
3. **Green Shade**: Bright green works best (like chroma key green)
4. **Avoid Green**: Don't have green objects in the background
5. **Stay Still**: Keep the camera stationary after capturing background
6. **Adjust HSV**: Use trackbars if green detection is not perfect

## 🎬 Recording Videos

Press **'S'** to start recording. The application will:
- Record for 30 seconds automatically
- Save as `invisible_cloth_YYYYMMDD_HHMMSS.avi`
- Show a red "REC" indicator with countdown
- Auto-stop after 30 seconds

## 🔧 Technical Details

### Processing Pipeline

```
Camera Frame (BGR)
    ↓
Convert to HSV
    ↓
Create Green Mask (cv2.inRange)
    ↓
Erosion (noise removal)
    ↓
Dilation (hole filling)
    ↓
Gaussian Blur (edge smoothing)
    ↓
Create Inverse Mask
    ↓
Extract Foreground (bitwise_and)
    ↓
Extract Background (bitwise_and)
    ↓
Blend (cv2.add)
    ↓
Final Invisible Frame
```

### Default HSV Range

```python
Lower Green: [40, 100, 50]   # [Hue, Saturation, Value]
Upper Green: [80, 255, 255]
```

### Performance Optimizations

- Frame resizing to 640x480
- Efficient morphological operations
- Optimized kernel sizes
- Real-time FPS monitoring

## 🐛 Troubleshooting

**Camera not detected?**
- Check if another application is using the camera
- Try changing `CAMERA_INDEX` in the code (0, 1, 2, etc.)

**Green not detected properly?**
- Adjust HSV trackbars in real-time
- Ensure good lighting conditions
- Try a brighter shade of green

**Low FPS?**
- Close other applications
- Reduce frame resolution in the code
- Check CPU usage

**Background not stable?**
- Ensure camera is on a tripod or stable surface
- Recapture background if camera moves

## 📝 License

Free to use for educational and personal projects!

## 🙏 Credits

Created with ❤️ using OpenCV and NumPy

---

**Enjoy your invisibility powers! 🎭✨**
