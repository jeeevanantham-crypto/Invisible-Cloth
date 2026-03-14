# 🚀 QUICK START GUIDE - Invisible Cloth

## Step-by-Step Instructions

### 1️⃣ Run the Application
```bash
python invisible_cloth.py
```

### 2️⃣ Capture Background
- **Move completely out of the camera frame**
- Make sure the background is clean and static
- Press **'B'** key to capture the background
- You should see: "✅ Background captured successfully!"

### 3️⃣ Wear Green Clothing
- Put on a **GREEN shirt, cloth, or fabric**
- The greener and brighter, the better!
- Step back into the camera frame

### 4️⃣ Enable Invisibility
- Press **'T'** to toggle invisibility ON
- Watch the magic happen! 🎭✨
- The green areas should now show the background

### 5️⃣ Fine-Tune (If Needed)
If the green detection isn't perfect:
- Look at the **"Green Mask"** window
- Adjust the trackbars:
  - **LOW_H** and **HIGH_H** control the green hue range
  - **LOW_S** and **HIGH_S** control color saturation
  - **LOW_V** and **HIGH_V** control brightness
- The mask should show white where green is detected

### 6️⃣ Record Your Invisibility
- Press **'S'** to start recording
- Recording will automatically stop after 30 seconds
- Video saved as: `invisible_cloth_YYYYMMDD_HHMMSS.avi`

### 7️⃣ Exit
- Press **'Q'** to quit the application

---

## 🎯 Pro Tips

1. **Best Green Shade**: Use bright lime green or chroma key green
2. **Lighting**: Ensure even lighting without harsh shadows
3. **Camera Position**: Keep camera stable (use tripod if possible)
4. **Background**: Avoid green objects in the background
5. **Movement**: Stay in frame after capturing background

---

## ⚠️ Common Issues

**Problem**: Green not detected
- **Solution**: Adjust HSV trackbars, especially LOW_S and HIGH_S

**Problem**: Too much detected as green
- **Solution**: Narrow the HSV range using trackbars

**Problem**: Edges look rough
- **Solution**: The Gaussian blur is already optimized, but you can modify BLUR_KERNEL in code

**Problem**: Camera not found
- **Solution**: Check if camera is connected and not used by another app

---

## 📊 What You'll See

### Window 1: Original
- Raw camera feed
- Status information
- FPS counter
- Control hints

### Window 2: Green Mask
- White = Detected green areas
- Black = Non-green areas
- HSV adjustment trackbars

### Window 3: Invisible Cloth
- **THE MAGIC HAPPENS HERE!** 🎭
- Final invisibility effect
- Green areas replaced with background

---

**Ready to become invisible? Run the script now!** 🚀
