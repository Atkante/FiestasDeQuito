import pygame

class Block:
    def __init__(self, x, y, width, height, color_or_image_path):
        self.rect = pygame.Rect(x, y, width, height)
        self.image = None
        self.color = (255, 0, 0) # Default fallback

        if isinstance(color_or_image_path, str):
            try:
                img = pygame.image.load(color_or_image_path)
                self.image = pygame.transform.scale(img, (width, height))
            except Exception as e:
                print(f"Failed to load block image {color_or_image_path}: {e}")
        else:
            self.color = color_or_image_path
            
        self.is_held = False
        self.offset_x = 0
        self.offset_y = 0

    def draw(self, surface):
        if self.image:
            surface.blit(self.image, self.rect)
            if self.is_held:
                # Draw a border to indicate selection
                pygame.draw.rect(surface, (0, 255, 255), self.rect, 3)
        else:
            color = (min(self.color[0] + 50, 255), min(self.color[1] + 50, 255), min(self.color[2] + 50, 255)) if self.is_held else self.color
            pygame.draw.rect(surface, color, self.rect)
            pygame.draw.rect(surface, (255, 255, 255), self.rect, 2) # Border

    def update(self, cursor_pos, is_grabbing):
        """
        cursor_pos: tuple (x, y) of the cursor (wrist midpoint)
        is_grabbing: bool, whether the user is grabbing (wrists together)
        """
        if cursor_pos is None:
            self.is_held = False
            return

        x, y = cursor_pos

        if self.is_held:
            if is_grabbing:
                # Continue holding
                self.rect.x = x - self.offset_x
                self.rect.y = y - self.offset_y
            else:
                # Release
                self.is_held = False
        else:
            if is_grabbing:
                # Check if grabbing
                if self.rect.collidepoint(x, y):
                    self.is_held = True
                    self.offset_x = x - self.rect.x
                    self.offset_y = y - self.rect.y
