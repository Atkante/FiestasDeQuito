import cv2
import pygame
import numpy as np
from pose_tracker import PoseTracker
from block import Block

from menu import BlockMenu

def main():
    # Initialize Pygame
    pygame.init()
    info = pygame.display.Info()
    
    # Fullscreen mode
    w_screen, h_screen = info.current_w, info.current_h
    screen = pygame.display.set_mode((w_screen, h_screen), pygame.FULLSCREEN)
    pygame.display.set_caption("Interactive Block Projector")
    clock = pygame.time.Clock()

    # Initialize Camera
    cap = cv2.VideoCapture(0)
    w_cam, h_cam = 640, 480
    cap.set(3, w_cam)
    cap.set(4, h_cam)

    # Initialize Pose Tracker
    detector = PoseTracker(detection_con=0.7, track_con=0.7)

    # Create Blocks List (Empty initially)
    blocks = []
    
    # Define sizes
    # Larguero: Longer (wider)
    w_larguero, h_larguero = 400, 250
    # Torre: Taller
    w_torre, h_torre = 250, 250

    # Define Menu Templates
    templates = [
        {'width': w_larguero, 'height': h_larguero, 'image_path': "img/larguero derecho.png"},
        {'width': w_larguero, 'height': h_larguero, 'image_path': "img/larguero izquierdo.png"},
        {'width': w_torre, 'height': h_torre, 'image_path': "img/torre derecha.png"},
        {'width': w_torre, 'height': h_torre, 'image_path': "img/torre Izquierda.png"}
    ]

    # Create Menu at the bottom
    menu_height = 150
    menu = BlockMenu(0, h_screen - menu_height, w_screen, menu_height, templates)

    # Load Background Image
    bg_image_path = "img/Gemini_Generated_Image_vn8ondvn8ondvn8o(1).png"
    try:
        bg_img = pygame.image.load(bg_image_path)
        bg_img = pygame.transform.scale(bg_img, (w_screen, h_screen))
    except pygame.error as e:
        print(f"Could not load background image: {e}")
        bg_img = None

    running = True
    while running:
        # 1. Pygame Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
            # Optional: Clear blocks with 'C' key
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_c:
                    blocks = []

        # 2. Read Camera
        success, img = cap.read()
        if not success:
            print("Failed to read camera")
            continue

        # Mirror the image for intuitive interaction
        img = cv2.flip(img, 1)

        # 3. Process Pose
        img = detector.find_pose(img, draw=False) # We don't need to draw on the camera image since we don't show it
        lm_list = detector.find_position(img)

        cursor_pos = None
        is_grabbing = False

        if len(lm_list) != 0:
            # Get cursor (midpoint of wrists) and grab status
            cursor_pos_cam, is_grabbing = detector.get_cursor_and_grab(lm_list)
            
            if cursor_pos_cam:
                # Map camera coordinates to screen coordinates
                # Camera: 0..w_cam, 0..h_cam
                # Screen: 0..w_screen, 0..h_screen
                cam_x, cam_y = cursor_pos_cam
                screen_x = np.interp(cam_x, [0, w_cam], [0, w_screen])
                screen_y = np.interp(cam_y, [0, h_cam], [0, h_screen])
                cursor_pos = (int(screen_x), int(screen_y))

        # 4. Update Blocks
        # We process blocks in reverse order so top blocks are grabbed first if overlapping
        # But for simplicity, let's just loop. If we want z-ordering, we'd need to manage it.
        # To avoid grabbing multiple blocks, we can break after grabbing one.
        
        grabbed_block = None
        
        # Check if we are already holding a block
        for block in blocks:
            if block.is_held:
                grabbed_block = block
                break
        
        if grabbed_block:
            grabbed_block.update(cursor_pos, is_grabbing)
        else:
            # Check for new grabs from existing blocks
            # Check top-most first (drawn last)
            for block in reversed(blocks): 
                block.update(cursor_pos, is_grabbing)
                if block.is_held:
                    grabbed_block = block
                    break
            
            # If still not holding anything, check menu for spawn
            if not grabbed_block and is_grabbing:
                new_block = menu.check_spawn(cursor_pos, is_grabbing)
                if new_block:
                    blocks.append(new_block)
                    grabbed_block = new_block

        # Trash Logic
        trash_rect = pygame.Rect(w_screen // 2 - 50, 0, 100, 100)
        
        # Check for deletion (Release on Trash)
        # We need to know if a block was just released on the trash
        # The easiest way is to check if any block is overlapping the trash and is NOT held, 
        # but we only want to delete if it was *just* dropped there. 
        # Actually, if we just check overlap and not held, it works for "dropping".
        
        for i in range(len(blocks) - 1, -1, -1):
            block = blocks[i]
            if not block.is_held and trash_rect.colliderect(block.rect):
                blocks.pop(i)

        # 5. Draw
        if bg_img:
            screen.blit(bg_img, (0, 0))
        else:
            screen.fill((0, 0, 0)) # Black background fallback

        # Draw Menu
        menu.draw(screen)
        
        # Draw Trash X if holding a block
        if grabbed_block:
            # Draw a semi-transparent red box or just a red X
            pygame.draw.rect(screen, (200, 0, 0), trash_rect)
            pygame.draw.line(screen, (255, 255, 255), (trash_rect.left + 20, trash_rect.top + 20), (trash_rect.right - 20, trash_rect.bottom - 20), 5)
            pygame.draw.line(screen, (255, 255, 255), (trash_rect.left + 20, trash_rect.bottom - 20), (trash_rect.right - 20, trash_rect.top + 20), 5)
            
            # Highlight if hovering over trash
            if trash_rect.colliderect(grabbed_block.rect):
                pygame.draw.rect(screen, (255, 0, 0), trash_rect, 5)

        # Optional: Draw cursor for feedback
        if cursor_pos:
            cursor_color = (0, 255, 255) if is_grabbing else (255, 0, 255)
            pygame.draw.circle(screen, cursor_color, cursor_pos, 15)

        for block in blocks:
            block.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    cap.release()
    pygame.quit()

if __name__ == "__main__":
    main()
