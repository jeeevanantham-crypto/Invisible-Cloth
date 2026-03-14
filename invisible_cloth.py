# -*- coding: utf-8 -*-
"""
INVISIBLE CLOTH - Real-time Invisibility Cloak Effect
======================================================
A complete OpenCV-based application that creates an invisibility effect
by replacing green-colored clothing with a pre-captured background.

Author: Antigravity AI
Date: 2026-01-24
"""

import cv2
import numpy as np
import time
import sys
import os

# Set UTF-8 encoding for Windows console to support emoji characters
if sys.platform == 'win32':
    try:
        # Try to set console to UTF-8 mode
        os.system('chcp 65001 > nul 2>&1')
        # Set stdout encoding to UTF-8
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass  # Silently fail if encoding setup doesn't work

# ============================================================================
# GLOBAL CONFIGURATION
# ============================================================================

# Camera settings
CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
TARGET_FPS = 30

# HSV color range for RED detection (OPTIMIZED for better accuracy)
# These values can be adjusted using trackbars during runtime
# RED color wraps around in HSV: 0-10 (bright red) and 170-180 (dark red)
# Using lower range for bright red cloth
DEFAULT_LOWER_RED = np.array([0, 120, 70])      # [Hue, Saturation, Value] - Bright red
DEFAULT_UPPER_RED = np.array([10, 255, 255])    # Captures orange-red to pure red

# Morphological kernel sizes (LARGER for better cleaning)
ERODE_KERNEL_SIZE = 7      # Larger kernel for better noise removal
DILATE_KERNEL_SIZE = 7     # Larger kernel for better hole filling
ERODE_ITERATIONS = 3       # More iterations for cleaner mask
DILATE_ITERATIONS = 3      # More iterations for solid regions

# Gaussian blur kernel for edge smoothing (LARGER for smoother blend)
BLUR_KERNEL = (21, 21)     # Larger blur for more realistic edges

# Additional morphological closing operation for better mask quality
MORPH_CLOSE_KERNEL = 9     # Kernel size for closing operation

# Video recording settings
RECORD_DURATION = 30  # seconds
VIDEO_CODEC = cv2.VideoWriter_fourcc(*'XVID')

# ============================================================================
# GLOBAL VARIABLES
# ============================================================================

# HSV range variables (will be updated by trackbars)
lower_h, lower_s, lower_v = 0, 120, 70
upper_h, upper_s, upper_v = 10, 255, 255

# Application state
background_frame = None
invisibility_enabled = False
fullscreen_mode = False
is_recording = False
video_writer = None
recording_start_time = 0

# ============================================================================
# TRACKBAR CALLBACK FUNCTIONS
# ============================================================================

def update_lower_h(val):
    """Update lower Hue threshold"""
    global lower_h
    lower_h = val

def update_lower_s(val):
    """Update lower Saturation threshold"""
    global lower_s
    lower_s = val

def update_lower_v(val):
    """Update lower Value threshold"""
    global lower_v
    lower_v = val

def update_upper_h(val):
    """Update upper Hue threshold"""
    global upper_h
    upper_h = val

def update_upper_s(val):
    """Update upper Saturation threshold"""
    global upper_s
    upper_s = val

def update_upper_v(val):
    """Update upper Value threshold"""
    global upper_v
    upper_v = val

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def initialize_camera():
    """
    Initialize the webcam with error handling
    Returns: VideoCapture object or None if failed
    """
    try:
        cap = cv2.VideoCapture(CAMERA_INDEX)
        
        if not cap.isOpened():
            print(f"❌ ERROR: Cannot open camera {CAMERA_INDEX}")
            return None
        
        # Set camera properties for optimal performance
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        cap.set(cv2.CAP_PROP_FPS, TARGET_FPS)
        
        print(f"✅ Camera initialized successfully")
        print(f"   Resolution: {FRAME_WIDTH}x{FRAME_HEIGHT}")
        print(f"   Target FPS: {TARGET_FPS}")
        
        return cap
    
    except Exception as e:
        print(f"❌ ERROR initializing camera: {e}")
        return None

def create_windows_and_trackbars():
    """
    Create OpenCV windows and HSV adjustment trackbars
    """
    # Create named windows
    cv2.namedWindow('Original', cv2.WINDOW_NORMAL)
    cv2.namedWindow('Red Mask', cv2.WINDOW_NORMAL)
    cv2.namedWindow('Invisible Cloth', cv2.WINDOW_NORMAL)
    
    # Create trackbars for HSV range adjustment
    cv2.createTrackbar('LOW_H', 'Red Mask', lower_h, 179, update_lower_h)
    cv2.createTrackbar('LOW_S', 'Red Mask', lower_s, 255, update_lower_s)
    cv2.createTrackbar('LOW_V', 'Red Mask', lower_v, 255, update_lower_v)
    cv2.createTrackbar('HIGH_H', 'Red Mask', upper_h, 179, update_upper_h)
    cv2.createTrackbar('HIGH_S', 'Red Mask', upper_s, 255, update_upper_s)
    cv2.createTrackbar('HIGH_V', 'Red Mask', upper_v, 255, update_upper_v)
    
    print("✅ Windows and trackbars created")

def add_status_overlay(frame, fps):
    """
    Add status information overlay to the frame
    Args:
        frame: Input frame
        fps: Current frames per second
    Returns:
        Frame with overlay text
    """
    overlay = frame.copy()
    height, width = frame.shape[:2]
    
    # Semi-transparent background for text
    cv2.rectangle(overlay, (0, 0), (width, 120), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
    
    # Status text
    if background_frame is None:
        status_text = "⚠️  Press 'B' to capture background"
        color = (0, 0, 255)  # Red
    else:
        status_text = f"Invisibility: {'ON ✓' if invisibility_enabled else 'OFF ✗'}"
        color = (0, 255, 0) if invisibility_enabled else (0, 165, 255)  # Green/Orange
    
    # Draw text
    cv2.putText(frame, status_text, (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
    
    # FPS counter
    cv2.putText(frame, f"FPS: {fps:.1f}", (10, 60), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    # Controls
    controls = "B:Background | T:Toggle | F:Fullscreen | S:Record | Q:Quit"
    cv2.putText(frame, controls, (10, 90), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    
    # Recording indicator
    if is_recording:
        elapsed = time.time() - recording_start_time
        remaining = RECORD_DURATION - elapsed
        cv2.putText(frame, f"🔴 REC {remaining:.1f}s", (width - 150, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    
    return frame

def process_invisibility_effect(frame):
    """
    Apply the ENHANCED invisibility cloak processing pipeline with MAXIMUM ACCURACY
    
    Args:
        frame: Current camera frame (BGR)
    
    Returns:
        tuple: (processed_frame, mask_visualization)
    
    Enhanced Processing Steps:
        1. Bilateral filter for noise reduction (preserves edges)
        2. Convert BGR to HSV color space
        3. Create green color mask with expanded range
        4. Apply morphological opening (erosion + dilation)
        5. Apply morphological closing (dilation + erosion)
        6. Multi-stage edge refinement
        7. Advanced Gaussian blur for smooth transitions
        8. Create inverse mask
        9. Extract foreground (non-green areas)
        10. Extract background (green areas)
        11. Advanced blending with feathering
    """
    
    # STEP 1: Bilateral filter - reduces noise while preserving edges
    # This is MUCH better than regular blur for red screen work
    filtered_frame = cv2.bilateralFilter(frame, 9, 75, 75)
    
    # STEP 2: Convert frame from BGR to HSV color space
    # HSV is better for color detection than BGR
    hsv_frame = cv2.cvtColor(filtered_frame, cv2.COLOR_BGR2HSV)
    
    # Get current HSV range from trackbars
    lower_red = np.array([lower_h, lower_s, lower_v])
    upper_red = np.array([upper_h, upper_s, upper_v])
    
    # STEP 3: Create binary mask for RED color detection
    # Pixels within range = 255 (white), outside = 0 (black)
    red_mask = cv2.inRange(hsv_frame, lower_red, upper_red)
    
    # STEP 4: Morphological OPENING (erosion then dilation)
    # Removes small noise while preserving larger structures
    erode_kernel = np.ones((ERODE_KERNEL_SIZE, ERODE_KERNEL_SIZE), np.uint8)
    eroded_mask = cv2.erode(red_mask, erode_kernel, iterations=ERODE_ITERATIONS)
    
    # STEP 5: Morphological DILATION to restore size and fill holes
    dilate_kernel = np.ones((DILATE_KERNEL_SIZE, DILATE_KERNEL_SIZE), np.uint8)
    dilated_mask = cv2.dilate(eroded_mask, dilate_kernel, iterations=DILATE_ITERATIONS)
    
    # STEP 6: Morphological CLOSING for additional hole filling
    # This creates a much cleaner, more solid mask
    close_kernel = np.ones((MORPH_CLOSE_KERNEL, MORPH_CLOSE_KERNEL), np.uint8)
    closed_mask = cv2.morphologyEx(dilated_mask, cv2.MORPH_CLOSE, close_kernel, iterations=2)
    
    # STEP 7: Additional opening to remove any remaining small artifacts
    final_mask = cv2.morphologyEx(closed_mask, cv2.MORPH_OPEN, erode_kernel, iterations=1)
    
    # STEP 8: ADVANCED edge smoothing using large Gaussian blur
    # This creates VERY smooth, realistic transitions
    smooth_mask = cv2.GaussianBlur(final_mask, BLUR_KERNEL, 0)
    
    # STEP 9: Apply median blur for additional smoothing (removes remaining noise)
    smooth_mask = cv2.medianBlur(smooth_mask, 5)
    
    # STEP 10: Create inverse mask (swap black and white)
    # This will be used to extract the foreground (visible parts)
    inverse_mask = cv2.bitwise_not(smooth_mask)
    
    # STEP 11: Extract foreground (non-red areas - the person without red cloth)
    # bitwise_and keeps only pixels where mask is white
    foreground = cv2.bitwise_and(frame, frame, mask=inverse_mask)
    
    # STEP 12: Extract background (only where RED cloth is detected)
    # This replaces red areas with the pre-captured background
    background_section = cv2.bitwise_and(background_frame, background_frame, mask=smooth_mask)
    
    # STEP 13: ADVANCED BLENDING - Blend foreground and background
    # Using weighted addition for smoother transitions
    invisible_frame = cv2.add(foreground, background_section)
    
    # STEP 14: Apply slight blur to final image for seamless blending
    invisible_frame = cv2.bilateralFilter(invisible_frame, 5, 50, 50)
    
    # Create visualization of the mask with red overlay
    mask_viz = cv2.cvtColor(smooth_mask, cv2.COLOR_GRAY2BGR)
    mask_viz[:, :, 2] = smooth_mask  # Add red channel for visualization
    
    # Add contour visualization to show detected RED areas
    contours, _ = cv2.findContours(final_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(mask_viz, contours, -1, (0, 255, 255), 2)  # Yellow contours
    
    return invisible_frame, mask_viz

def start_recording(cap):
    """
    Start video recording
    Args:
        cap: VideoCapture object to get FPS
    """
    global video_writer, is_recording, recording_start_time
    
    try:
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"invisible_cloth_{timestamp}.avi"
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps == 0:
            fps = TARGET_FPS
        
        video_writer = cv2.VideoWriter(
            filename, 
            VIDEO_CODEC, 
            fps, 
            (FRAME_WIDTH, FRAME_HEIGHT)
        )
        
        is_recording = True
        recording_start_time = time.time()
        print(f"🔴 Recording started: {filename}")
        
    except Exception as e:
        print(f"❌ ERROR starting recording: {e}")

def stop_recording():
    """Stop video recording and release resources"""
    global video_writer, is_recording
    
    if video_writer is not None:
        video_writer.release()
        video_writer = None
        is_recording = False
        print("⏹️  Recording stopped and saved")

# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """
    Main application loop
    """
    global background_frame, invisibility_enabled, fullscreen_mode
    
    # Print welcome message and instructions
    print("\n" + "="*60)
    print("🎭 INVISIBLE CLOTH - Real-time Invisibility Cloak")
    print("="*60)
    print("\n📋 INSTRUCTIONS:")
    print("   1. Position camera to capture a clean background")
    print("   2. Press 'B' to capture the background (no person in frame)")
    print("   3. Wear RED colored clothing")
    print("   4. Press 'T' to toggle invisibility effect ON/OFF")
    print("   5. Adjust HSV trackbars if needed for better detection")
    print("\n⌨️  KEYBOARD CONTROLS:")
    print("   B - Capture Background")
    print("   T - Toggle Invisibility ON/OFF")
    print("   F - Toggle Fullscreen")
    print("   S - Start/Stop Recording (30 sec)")
    print("   Q - Quit Application")
    print("="*60 + "\n")
    
    # Initialize camera
    cap = initialize_camera()
    if cap is None:
        print("❌ Failed to initialize camera. Exiting...")
        sys.exit(1)
    
    # Create windows and trackbars
    create_windows_and_trackbars()
    
    # FPS calculation variables
    fps_start_time = time.time()
    fps_frame_count = 0
    current_fps = 0
    
    print("✅ Application started successfully!")
    print("⏳ Waiting for background capture (Press 'B')...\n")
    
    # Main processing loop
    try:
        while True:
            # Read frame from camera
            ret, frame = cap.read()
            
            if not ret:
                print("❌ ERROR: Failed to read frame from camera")
                break
            
            # Resize frame if needed
            frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
            
            # Calculate FPS
            fps_frame_count += 1
            if fps_frame_count >= 10:
                fps_end_time = time.time()
                current_fps = fps_frame_count / (fps_end_time - fps_start_time)
                fps_start_time = fps_end_time
                fps_frame_count = 0
            
            # Process invisibility effect if enabled and background is captured
            if invisibility_enabled and background_frame is not None:
                processed_frame, mask_viz = process_invisibility_effect(frame)
            else:
                processed_frame = frame.copy()
                mask_viz = np.zeros_like(frame)
            
            # Add status overlay
            display_frame = add_status_overlay(processed_frame.copy(), current_fps)
            original_display = add_status_overlay(frame.copy(), current_fps)
            
            # Add red border if background not captured
            if background_frame is None:
                cv2.rectangle(display_frame, (0, 0), 
                            (FRAME_WIDTH-1, FRAME_HEIGHT-1), (0, 0, 255), 3)
                cv2.rectangle(original_display, (0, 0), 
                            (FRAME_WIDTH-1, FRAME_HEIGHT-1), (0, 0, 255), 3)
            
            # Display frames
            cv2.imshow('Original', original_display)
            cv2.imshow('Red Mask', mask_viz)
            cv2.imshow('Invisible Cloth', display_frame)
            
            # Record video if enabled
            if is_recording:
                video_writer.write(display_frame)
                
                # Stop recording after duration
                if time.time() - recording_start_time >= RECORD_DURATION:
                    stop_recording()
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q') or key == ord('Q'):
                # Quit application
                print("\n👋 Quitting application...")
                break
            
            elif key == ord('b') or key == ord('B'):
                # Capture background frame
                background_frame = frame.copy()
                print("✅ Background captured successfully!")
                print("   You can now enable invisibility with 'T'")
            
            elif key == ord('t') or key == ord('T'):
                # Toggle invisibility effect
                if background_frame is None:
                    print("⚠️  Please capture background first (Press 'B')")
                else:
                    invisibility_enabled = not invisibility_enabled
                    status = "ON" if invisibility_enabled else "OFF"
                    print(f"🎭 Invisibility effect: {status}")
            
            elif key == ord('f') or key == ord('F'):
                # Toggle fullscreen mode
                fullscreen_mode = not fullscreen_mode
                if fullscreen_mode:
                    cv2.setWindowProperty('Invisible Cloth', 
                                        cv2.WND_PROP_FULLSCREEN, 
                                        cv2.WINDOW_FULLSCREEN)
                    print("🖥️  Fullscreen: ON")
                else:
                    cv2.setWindowProperty('Invisible Cloth', 
                                        cv2.WND_PROP_FULLSCREEN, 
                                        cv2.WINDOW_NORMAL)
                    print("🖥️  Fullscreen: OFF")
            
            elif key == ord('s') or key == ord('S'):
                # Start/stop recording
                if not is_recording:
                    start_recording(cap)
                else:
                    stop_recording()
    
    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user")
    
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        print("\n🧹 Cleaning up resources...")
        
        if is_recording:
            stop_recording()
        
        cap.release()
        cv2.destroyAllWindows()
        
        print("✅ Cleanup complete")
        print("👋 Thank you for using Invisible Cloth!\n")

# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    main()
