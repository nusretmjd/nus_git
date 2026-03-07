#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
俄罗斯方块 - Tetris
使用 Pygame 实现的经典俄罗斯方块游戏
"""

import pygame
import random
import sys

# 初始化 Pygame
pygame.init()

# 游戏常量
CELL_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SCREEN_WIDTH = CELL_SIZE * GRID_WIDTH + 200  # 右侧留出信息区
SCREEN_HEIGHT = CELL_SIZE * GRID_HEIGHT
FPS = 60

# 颜色定义 (R, G, B)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (40, 40, 40)

# 方块颜色 - 经典俄罗斯方块配色
COLORS = [
    (0, 0, 0),           # 0 - 空
    (0, 255, 255),       # 1 - I 青色
    (255, 255, 0),       # 2 - O 黄色
    (128, 0, 128),       # 3 - T 紫色
    (0, 255, 0),         # 4 - S 绿色
    (255, 0, 0),         # 5 - Z 红色
    (0, 0, 255),         # 6 - J 蓝色
    (255, 165, 0),       # 7 - L 橙色
]

# 俄罗斯方块形状定义 (每个形状的旋转状态)
SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[2, 2], [2, 2]],  # O
    [[0, 3, 0], [3, 3, 3]],  # T
    [[0, 4, 4], [4, 4, 0]],  # S
    [[5, 5, 0], [0, 5, 5]],  # Z
    [[6, 0, 0], [6, 6, 6]],  # J
    [[0, 0, 7], [7, 7, 7]],  # L
]


class Tetromino:
    """俄罗斯方块形状类"""
    
    def __init__(self, shape_type=None):
        if shape_type is None:
            shape_type = random.randint(0, len(SHAPES) - 1)
        self.type = shape_type
        self.shape = [row[:] for row in SHAPES[shape_type]]
        self.x = GRID_WIDTH // 2 - len(self.shape[0]) // 2
        self.y = 0
        self.color = shape_type + 1
    
    def rotate(self):
        """顺时针旋转"""
        self.shape = [list(row) for row in zip(*self.shape[::-1])]
    
    def get_cells(self):
        """获取当前方块占用的所有格子坐标"""
        cells = []
        for y, row in enumerate(self.shape):
            for x, cell in enumerate(row):
                if cell:
                    cells.append((self.x + x, self.y + y))
        return cells


class TetrisGame:
    """俄罗斯方块游戏主类"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("俄罗斯方块 - Tetris")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 48)
        self.reset_game()
    
    def reset_game(self):
        """重置游戏状态"""
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = Tetromino()
        self.next_piece = Tetromino()
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.game_over = False
        self.fall_time = 0
        self.fall_speed = 500  # 毫秒
    
    def valid_move(self, piece, dx=0, dy=0, shape=None):
        """检查移动是否有效"""
        cells = []
        s = shape if shape is not None else piece.shape
        for y, row in enumerate(s):
            for x, cell in enumerate(row):
                if cell:
                    nx, ny = piece.x + x + dx, piece.y + y + dy
                    if nx < 0 or nx >= GRID_WIDTH or ny >= GRID_HEIGHT:
                        return False
                    if ny >= 0 and self.grid[ny][nx]:
                        return False
        return True
    
    def lock_piece(self):
        """将当前方块锁定到网格"""
        for x, y in self.current_piece.get_cells():
            if 0 <= y < GRID_HEIGHT and 0 <= x < GRID_WIDTH:
                self.grid[y][x] = self.current_piece.color
        
        # 检查并消除满行
        lines = self.clear_lines()
        if lines:
            self.lines_cleared += lines
            self.score += [0, 100, 300, 500, 800][lines] * self.level
            self.level = self.lines_cleared // 10 + 1
            self.fall_speed = max(100, 500 - (self.level - 1) * 50)
        
        # 生成新方块
        self.current_piece = self.next_piece
        self.next_piece = Tetromino()
        
        if not self.valid_move(self.current_piece):
            self.game_over = True
    
    def clear_lines(self):
        """消除满行，返回消除的行数"""
        full_rows = []
        for y in range(GRID_HEIGHT):
            if all(self.grid[y][x] for x in range(GRID_WIDTH)):
                full_rows.append(y)
        
        for y in full_rows:
            del self.grid[y]
            self.grid.insert(0, [0 for _ in range(GRID_WIDTH)])
        
        return len(full_rows)
    
    def move(self, dx):
        """左右移动"""
        if self.valid_move(self.current_piece, dx=dx):
            self.current_piece.x += dx
            return True
        return False
    
    def rotate_piece(self):
        """旋转方块"""
        old_shape = [row[:] for row in self.current_piece.shape]
        self.current_piece.rotate()
        if not self.valid_move(self.current_piece, shape=self.current_piece.shape):
            self.current_piece.shape = old_shape
    
    def hard_drop(self):
        """硬降落（直接落到底）"""
        while self.valid_move(self.current_piece, dy=1):
            self.current_piece.y += 1
            self.score += 2
        self.lock_piece()
    
    def soft_drop(self):
        """软降落（加速下落）"""
        if self.valid_move(self.current_piece, dy=1):
            self.current_piece.y += 1
            self.score += 1
            return True
        return False
    
    def draw_cell(self, x, y, color, offset_x=0, offset_y=0, size=None):
        """绘制单个格子"""
        sz = size or CELL_SIZE
        px = offset_x + x * sz
        py = offset_y + y * sz
        pygame.draw.rect(self.screen, color, (px, py, sz - 1, sz - 1))
        if color != BLACK and color != DARK_GRAY:
            # 高光
            pygame.draw.line(self.screen, WHITE, (px, py), (px + sz - 1, py), 1)
            pygame.draw.line(self.screen, WHITE, (px, py), (px, py + sz - 1), 1)
            pygame.draw.line(self.screen, GRAY, (px + sz - 1, py), (px + sz - 1, py + sz - 1), 1)
            pygame.draw.line(self.screen, GRAY, (px, py + sz - 1), (px + sz - 1, py + sz - 1), 1)
    
    def draw_grid(self):
        """绘制游戏网格"""
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                color = COLORS[self.grid[y][x]] if self.grid[y][x] else DARK_GRAY
                self.draw_cell(x, y, color)
        
        # 绘制当前方块
        for x, y in self.current_piece.get_cells():
            if y >= 0:
                self.draw_cell(x, y, COLORS[self.current_piece.color])
        
        # 网格线
        for x in range(GRID_WIDTH + 1):
            pygame.draw.line(self.screen, GRAY,
                           (x * CELL_SIZE, 0), (x * CELL_SIZE, SCREEN_HEIGHT), 1)
        for y in range(GRID_HEIGHT + 1):
            pygame.draw.line(self.screen, GRAY,
                           (0, y * CELL_SIZE), (GRID_WIDTH * CELL_SIZE, y * CELL_SIZE), 1)
    
    def draw_sidebar(self):
        """绘制右侧信息栏"""
        sidebar_x = GRID_WIDTH * CELL_SIZE + 10
        
        # 下一个方块
        text = self.font.render("下一个:", True, WHITE)
        self.screen.blit(text, (sidebar_x, 20))
        for y, row in enumerate(self.next_piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    self.draw_cell(x, y, COLORS[self.next_piece.color],
                                offset_x=sidebar_x, offset_y=60, size=20)
        
        # 分数
        score_text = self.font.render(f"分数: {self.score}", True, WHITE)
        self.screen.blit(score_text, (sidebar_x, 180))
        
        level_text = self.font.render(f"等级: {self.level}", True, WHITE)
        self.screen.blit(level_text, (sidebar_x, 220))
        
        lines_text = self.font.render(f"消除: {self.lines_cleared}", True, WHITE)
        self.screen.blit(lines_text, (sidebar_x, 260))
        
        # 操作说明
        controls = [
            "← → 移动",
            "↑ 旋转",
            "↓ 软落",
            "空格 硬落",
            "R 重新开始",
            "Q 退出"
        ]
        for i, ctrl in enumerate(controls):
            ctrl_text = self.font.render(ctrl, True, GRAY)
            self.screen.blit(ctrl_text, (sidebar_x, 320 + i * 28))
    
    def draw_game_over(self):
        """绘制游戏结束画面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        go_text = self.big_font.render("游戏结束!", True, WHITE)
        score_text = self.font.render(f"最终分数: {self.score}", True, WHITE)
        restart_text = self.font.render("按 R 重新开始", True, WHITE)
        
        tw, th = go_text.get_size()
        self.screen.blit(go_text, (SCREEN_WIDTH // 2 - tw // 2, SCREEN_HEIGHT // 2 - 60))
        tw2, _ = score_text.get_size()
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - tw2 // 2, SCREEN_HEIGHT // 2))
        tw3, _ = restart_text.get_size()
        self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - tw3 // 2, SCREEN_HEIGHT // 2 + 50))
    
    def run(self):
        """主游戏循环"""
        while True:
            current_time = pygame.time.get_ticks()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if self.game_over:
                        if event.key == pygame.K_r:
                            self.reset_game()
                        elif event.key == pygame.K_q:
                            pygame.quit()
                            sys.exit()
                    else:
                        if event.key == pygame.K_LEFT:
                            self.move(-1)
                        elif event.key == pygame.K_RIGHT:
                            self.move(1)
                        elif event.key == pygame.K_UP:
                            self.rotate_piece()
                        elif event.key == pygame.K_DOWN:
                            self.soft_drop()
                        elif event.key == pygame.K_SPACE:
                            self.hard_drop()
                        elif event.key == pygame.K_r:
                            self.reset_game()
                        elif event.key == pygame.K_q:
                            pygame.quit()
                            sys.exit()
            
            # 自动下落
            if not self.game_over:
                if current_time - self.fall_time > self.fall_speed:
                    self.fall_time = current_time
                    if not self.soft_drop():
                        self.lock_piece()
            
            # 绘制
            self.screen.fill(BLACK)
            self.draw_grid()
            self.draw_sidebar()
            if self.game_over:
                self.draw_game_over()
            
            pygame.display.flip()
            self.clock.tick(FPS)


def main():
    game = TetrisGame()
    game.run()


if __name__ == "__main__":
    main()
