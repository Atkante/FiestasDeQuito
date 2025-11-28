import pygame
from block import Block

class BlockMenu:
    def __init__(self, x, y, width, height, block_templates):
        """
        block_templates: list of dicts with keys 'width', 'height', 'image_path'
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.color = (50, 50, 50)
        self.templates = []
        
        # Create template icons (scaled down versions of blocks)
        start_x = x + 20
        for tmpl in block_templates:
            # Create a small visual representation for the menu
            # We'll use a fixed height for icons in the menu to keep it tidy
            icon_h = height - 40
            scale = icon_h / tmpl['height']
            icon_w = int(tmpl['width'] * scale)
            
            # Ensure icon width isn't too massive if it's a long block
            if icon_w > 150:
                icon_w = 150
                
            icon_rect = pygame.Rect(start_x, y + 20, icon_w, icon_h)
            
            # Load image for icon
            icon_img = None
            try:
                img = pygame.image.load(tmpl['image_path'])
                icon_img = pygame.transform.scale(img, (icon_w, icon_h))
            except Exception as e:
                print(f"Failed to load menu icon: {e}")

            self.templates.append({
                'rect': icon_rect,
                'image': icon_img,
                'data': tmpl # Store original data to spawn
            })
            
            start_x += icon_w + 20

    def draw(self, surface):
        # Draw menu background (Transparent)
        # pygame.draw.rect(surface, self.color, self.rect) 
        # pygame.draw.rect(surface, (200, 200, 200), self.rect, 2)
        
        # Draw templates
        for tmpl in self.templates:
            if tmpl['image']:
                surface.blit(tmpl['image'], tmpl['rect'])
            else:
                pygame.draw.rect(surface, (100, 100, 100), tmpl['rect'])
            
            # Optional: Draw border around icons
            pygame.draw.rect(surface, (255, 255, 255), tmpl['rect'], 1)

    def check_spawn(self, cursor_pos, is_grabbing):
        """
        Returns a new Block if a template is grabbed.
        """
        if not is_grabbing or cursor_pos is None:
            return None
            
        x, y = cursor_pos
        
        for tmpl in self.templates:
            if tmpl['rect'].collidepoint(x, y):
                # Spawn new block centered at cursor
                data = tmpl['data']
                new_block = Block(
                    x - data['width'] // 2,
                    y - data['height'] // 2,
                    data['width'],
                    data['height'],
                    data['image_path']
                )
                new_block.is_held = True # Immediately hold it
                new_block.offset_x = data['width'] // 2
                new_block.offset_y = data['height'] // 2
                return new_block
        
        return None
