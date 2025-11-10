import pygame 
import random
TILE_SIZE = 100

EMPTY = 0 
GROUND = 1
DEATH_BLOCK = 2 
OBSTACLE = 3

class Player:
    def __init__(self):
        self.x = 200
        # スタート地点の地面の高さを計算
        # HEIGHT=1080, TILE_SIZE=100なので、map_height = 10
        # スタート台は5マス高い（y=5の位置が最上部）
        # ピクセル位置: 5 * 100 = 500px
        # プレイヤーはその上に立つ: 500 - 100 = 400px
        self.y = 350  # 地面より少し上から開始（重力で着地）
        self.width = 60
        self.height = 100
        self.color = (255, 0, 0)
        self.velocity_y = 0
        self.on_ground = False  # 落下して着地させる
        self.start_x = 200  # スタート地点のX座標
        self.max_distance = 0  # 最大到達距離
        
        # ブースト状態
        self.boost_active = False  # ブーストが有効かどうか
        self.boost_distance = 0  # ブーストで移動する距離
        self.boost_start_x = 0  # ブースト開始時のX座標

    def draw(self, screen, camera_x, y_offset):
        # プレイヤーの描画位置にカメラオフセットを適用
        draw_x = self.x - camera_x
        draw_y = self.y + y_offset
        
        # 人らしい形でプレイヤーを描画
        # 頭（四角形）- 肌色
        head_color = (255, 220, 177)  # 肌色
        head_size = 32  # 四角形のサイズ（フルHDサイズ）
        head_x = draw_x + (self.width - head_size) // 2
        head_y = draw_y + 4
        pygame.draw.rect(screen, head_color, (head_x, head_y, head_size, head_size))
        
        # 帽子（mario風の青い帽子）
        hat_color = (0, 0, 255)  # 青色
        hat_x = head_x - 4
        hat_y = head_y - 8
        hat_size = head_size + 8
        pygame.draw.rect(screen, hat_color, (hat_x, hat_y, hat_size, hat_size // 2))
        
        # 体（服）- 青色
        body_color = (0, 0, 255)  # 青色
        body_width = 40
        body_height = 50
        body_x = draw_x + (self.width - body_width) // 2
        body_y = draw_y + head_size + 8
        pygame.draw.rect(screen, body_color, (body_x, body_y, body_width, body_height))
        
        # 手（左右）を削除 - よりシンプルなデザイン
        # arm_width = 6
        # arm_height = 15
        # # 左手
        # left_arm_x = body_x - arm_width
        # left_arm_y = body_y + 5
        # pygame.draw.rect(screen, head_color, (left_arm_x, left_arm_y, arm_width, arm_height))
        # # 右手
        # right_arm_x = body_x + body_width
        # right_arm_y = body_y + 5
        # pygame.draw.rect(screen, head_color, (right_arm_x, right_arm_y, arm_width, arm_height))
        
        # 足（左右）- 茶色（靴）
        leg_color = (139, 69, 19)  # 茶色
        leg_width = 16
        leg_height = 24
        # 左足
        left_leg_x = body_x + 4
        left_leg_y = body_y + body_height
        pygame.draw.rect(screen, leg_color, (left_leg_x, left_leg_y, leg_width, leg_height))
        # 右足
        right_leg_x = body_x + body_width - leg_width - 4
        right_leg_y = body_y + body_height
        pygame.draw.rect(screen, leg_color, (right_leg_x, right_leg_y, leg_width, leg_height))
    
    def update(self, game_map):
        keys = pygame.key.get_pressed()
        
        # 左右移動（当たり判定付き）
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            new_x = self.x - 12
            if not game_map.check_collision(new_x, self.y, self.width, self.height):
                self.x = new_x
        
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            new_x = self.x + 12
            if not game_map.check_collision(new_x, self.y, self.width, self.height):
                self.x = new_x
        
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP]) and self.on_ground:
            self.velocity_y = -25
            self.on_ground = False
        
        # 重力処理
        if not self.on_ground:
            self.velocity_y += 1.2
        new_y = self.y + self.velocity_y
        
        # 縦方向の当たり判定
        if self.velocity_y > 0:  # 下降中
            if game_map.check_collision(self.x, new_y, self.width, self.height):
                # 地面に着地：プレイヤーの底辺の位置を計算
                bottom_y = new_y + self.height
                # 底辺が接触しているタイルのY座標
                tile_y = bottom_y // TILE_SIZE
                # プレイヤーを地面の上端に配置（-1ピクセルでめり込み防止）
                self.y = tile_y * TILE_SIZE - self.height - 1
                self.velocity_y = 0
                self.on_ground = True
            else:
                self.y = new_y
                self.on_ground = False
        elif self.velocity_y == 0 and self.on_ground:
            # 地面に立っている状態を維持
            # 下に少し移動して地面判定をチェック
            check_y = self.y + 2
            if not game_map.check_collision(self.x, check_y, self.width, self.height):
                # 地面がなくなった（ビルの端など）
                self.on_ground = False
        else:  # 上昇中
            if game_map.check_collision(self.x, new_y, self.width, self.height):
                # 頭が天井に当たった
                self.velocity_y = 0
                # 天井の下に配置
                tile_y = new_y // TILE_SIZE
                self.y = (tile_y + 1) * TILE_SIZE
            else:
                self.y = new_y
                self.on_ground = False
        
        # 死亡ブロックとの当たり判定
        if game_map.check_death_collision(self.x, self.y, self.width, self.height):
            self.reset_to_start(game_map)
        
        # 進行距離を更新（右方向への移動のみカウント）
        current_distance = max(0, self.x - self.start_x)
        if current_distance > self.max_distance:
            self.max_distance = current_distance
        
        # 画面下部の落下判定（セーフティネット）
        # 死亡フラグを返すように変更
        if self.y > 1200:  # 画面サイズに合わせて調整
            return True  # 死亡したことを通知
        return False  # 生存中
            
    def get_current_distance(self):
        """現在の進行距離を取得"""
        return max(0, self.x - self.start_x)
    
    def get_max_distance(self):
        """最大進行距離を取得"""
        return self.max_distance
            
    def reset_to_start(self, game_map):
        """プレイヤーをスタート地点にリセット"""
        self.x = 200
        self.y = 350  # 初期位置と同じ（重力で着地）
        self.velocity_y = 0
        self.on_ground = False  # 落下して着地させる
        # カメラもスタート地点にリセット
        game_map.camera_x = 0

class Item:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 40
        self.active = True  # アイテムが取得可能かどうか
    
    def draw(self, screen, camera_x, y_offset):
        if not self.active:
            return
        
        draw_x = self.x - camera_x
        draw_y = self.y + y_offset
        
        # 星型のブーストアイテムを描画
        center_x = draw_x + self.width // 2
        center_y = draw_y + self.height // 2
        
        # 星の色（明るい黄色）
        star_color = (255, 215, 0)
        
        # 星型を描画（5つの頂点）
        import math
        points = []
        for i in range(10):
            angle = math.pi / 2 + (2 * math.pi * i / 10)
            radius = 20 if i % 2 == 0 else 10
            px = center_x + radius * math.cos(angle)
            py = center_y - radius * math.sin(angle)
            points.append((px, py))
        
        pygame.draw.polygon(screen, star_color, points)
        
        # 輝きを追加（内側の小さな円）
        pygame.draw.circle(screen, (255, 255, 255), (center_x, center_y), 5)

class Enemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 30
        self.speed = 2
        self.direction = 1
        self.move_range = 100
        self.start_x = x
    
    def update(self):
        # 左右に移動
        self.x += self.speed * self.direction
        
        # 移動範囲を超えたら方向転換
        if self.x > self.start_x + self.move_range:
            self.direction = -1
        elif self.x < self.start_x - self.move_range:
            self.direction = 1
    
    def draw(self, screen, camera_x, y_offset):
        # 敵を野球ボールとして描画
        draw_x = self.x - camera_x
        draw_y = self.y + y_offset
        
        # 野球ボールの中心座標
        center_x = draw_x + self.width // 2
        center_y = draw_y + self.height // 2
        radius = self.width // 2
        
        # 野球ボールのベース色（白）
        ball_color = (255, 255, 255)
        pygame.draw.circle(screen, ball_color, (center_x, center_y), radius)
        
        # 縫い目の色（赤）
        stitch_color = (220, 20, 60)
        line_width = 2
        
        # 野球ボールの縫い目を「)(」のような形で表現（間を離す）
        # 左側の「)」- 矩形をさらに左にずらして右側に凸の弧を描画
        left_arc_rect = (draw_x - self.width * 3 // 4, draw_y + 2, self.width, self.height - 4)
        pygame.draw.arc(screen, stitch_color, left_arc_rect, 
                       -0.8, 0.8, line_width)
        
        # 右側の「(」- 矩形をさらに右にずらして左側に凸の弧を描画
        right_arc_rect = (draw_x + self.width * 3 // 4, draw_y + 2, self.width, self.height - 4)
        pygame.draw.arc(screen, stitch_color, right_arc_rect, 
                       2.34, 3.94, line_width)

class Map: 
    def __init__(self):
        self.map_height = HEIGHT // TILE_SIZE # 縦のマス数
        self.camera_x = 0  # カメラのX座標オフセット
        self.map_data = {}  # 辞書形式でマップデータを管理
        self.generated_max_x = 0  # 生成済みの最大X座標
        self.enemies = []  # 敵キャラのリスト
        self.items = []  # アイテムのリスト
        
        # 初期マップを生成
        self.generate_initial_map()

    def generate_initial_map(self):
        # スタート地点に確実に地面を配置（テスト用）
        start_tile_x = 2  # x=100の場合 100/50 = 2
        for by in range(5):  # 5マス高のスタート台
            y = self.map_height - 1 - by
            self.map_data[(start_tile_x, y)] = GROUND
            self.map_data[(start_tile_x + 1, y)] = GROUND
        
        # 最初の画面分（20マス分）を生成
        self.generate_buildings_in_range(4, 20)
        self.generated_max_x = max(self.generated_max_x, 20)

    def generate_buildings_in_range(self, start_x, end_x):
        x = start_x
        while x < end_x:
            # ビルの幅をランダムに決定（2-4マス）
            building_width = random.randint(2, 4)
            
            # ビルの高さをランダムに決定（5-7マス）- 極限難易度
            building_height = random.randint(5, 7)
            
            # ビルを描画
            for bx in range(building_width):
                if x + bx < end_x:
                    for by in range(building_height):
                        y = self.map_height - 1 - by
                        if (x + bx, y) not in self.map_data:
                            self.map_data[(x + bx, y)] = GROUND
            
            # ビルの上に敵キャラを配置（30%の確率）
            if random.random() < 0.3 and building_width >= 2:
                # ビルの最上部に敵を配置
                enemy_x = (x + building_width // 2) * TILE_SIZE
                enemy_y = (self.map_height - building_height - 1) * TILE_SIZE
                enemy = Enemy(enemy_x, enemy_y)
                enemy.move_range = building_width * TILE_SIZE // 2  # ビルの幅に応じて移動範囲を設定
                self.enemies.append(enemy)
            
            # ビルの上にアイテムを配置（3%の確率、敵がいない場合）
            elif random.random() < 0.03 and building_width >= 2:
                # ビルの最上部にアイテムを配置
                item_x = (x + building_width // 2) * TILE_SIZE - 20  # 中央に配置
                item_y = (self.map_height - building_height - 1) * TILE_SIZE - 20  # ビルの上（少し低く）
                item = Item(item_x, item_y)
                self.items.append(item)
            
            # ビル間の隙間（2マス）に死亡ブロックを配置
            # 一時的にコメントアウト（デバッグ用）
            # gap_x = x + building_width
            # for gap in range(2):  # 2マス分の隙間
            #     if gap_x + gap < end_x:
            #         # 地面レベルのみに死亡ブロックを配置
            #         y_pos = self.map_height - 1
            #         if (gap_x + gap, y_pos) not in self.map_data:
            #             self.map_data[(gap_x + gap, y_pos)] = DEATH_BLOCK
            
            # 次のビルの位置を計算（現在のビル幅 + ランダム間隔1-3マス）
            gap_size = random.randint(1, 3)
            x += building_width + gap_size
        
        # 生成した最大X座標を更新
        self.generated_max_x = max(self.generated_max_x, end_x)

    def update_camera(self, player_x):
        # プレイヤーが画面の右側に進んだらカメラを追従
        target_camera_x = player_x - 300  # プレイヤーを画面の左寄り（300px位置）に保持
        
        # カメラは後退しない（左に戻らない）
        if target_camera_x > self.camera_x:
            self.camera_x = target_camera_x
        
        # カメラの最小値は0（マップの左端より左に行かない）
        if self.camera_x < 0:
            self.camera_x = 0
        
        # プレイヤーが先に進んだら新しいマップを生成
        player_tile_x = player_x // TILE_SIZE
        if player_tile_x > self.generated_max_x - 10:  # プレイヤーが生成済みマップの終端に近づいたら
            new_start = self.generated_max_x
            new_end = new_start + 20  # 20マス先まで生成
            self.generate_buildings_in_range(new_start, new_end)

    def draw(self, screen):
        # カメラ位置から描画範囲を計算
        start_x = (self.camera_x // TILE_SIZE) - 1
        end_x = start_x + (WIDTH // TILE_SIZE) + 3
        
        # Y座標のオフセット（画面下部に合わせる）
        y_offset = HEIGHT - (self.map_height * TILE_SIZE)
        
        for (tile_x, tile_y), tile_type in self.map_data.items():
            if start_x <= tile_x <= end_x and tile_type != EMPTY:
                # タイルの描画位置を計算（カメラオフセットを適用）
                draw_x = tile_x * TILE_SIZE - self.camera_x
                draw_y = tile_y * TILE_SIZE + y_offset
                
                # 画面内にある場合のみ描画
                if draw_x >= -TILE_SIZE and draw_x < WIDTH + TILE_SIZE:
                    # タイルの種類に応じて色を変える
                    if tile_type == GROUND:
                        # ビルのベース色（濃いグレー）
                        base_color = (70, 70, 80)
                        pygame.draw.rect(screen, base_color, (draw_x, draw_y, TILE_SIZE, TILE_SIZE))
                        
                        # ビルに窓を追加
                        window_color = (255, 255, 255)  # 白色（電気がついている窓）
                        window_dark = (30, 30, 40)      # 暗い色（電気が消えている窓）
                        
                        # 窓のサイズと位置（大きな窓）
                        window_size = 16
                        window_spacing = 10
                        
                        # 2x3の窓配置
                        for row in range(3):  # 縦3列
                            for col in range(2):  # 横2行
                                window_x = draw_x + 8 + col * (window_size + window_spacing)
                                window_y = draw_y + 8 + row * (window_size + window_spacing)
                                
                                # ランダムに明るい窓か暗い窓かを決定
                                if (tile_x + tile_y + row + col) % 3 == 0:
                                    pygame.draw.rect(screen, window_color, (window_x, window_y, window_size, window_size))
                                else:
                                    pygame.draw.rect(screen, window_dark, (window_x, window_y, window_size, window_size))
                        
                    elif tile_type == DEATH_BLOCK:
                        color = (255, 0, 0)    # 赤色（死亡ブロック）
                        pygame.draw.rect(screen, color, (draw_x, draw_y, TILE_SIZE, TILE_SIZE))
                    elif tile_type == OBSTACLE:
                        color = (128, 128, 128)  # 灰色（障害物）
                        pygame.draw.rect(screen, color, (draw_x, draw_y, TILE_SIZE, TILE_SIZE))

    def get_tile_at(self, pixel_x, pixel_y):
        """指定したピクセル座標のタイル種類を取得"""
        tile_x = pixel_x // TILE_SIZE
        tile_y = pixel_y // TILE_SIZE
        return self.map_data.get((tile_x, tile_y), EMPTY)
    
    def check_collision(self, x, y, width, height):
        """矩形の当たり判定をチェック（対象：GROUND, OBSTACLE）"""
        # 矩形の範囲内のタイルをすべてチェック
        left_tile = int(x // TILE_SIZE)
        right_tile = int((x + width - 1) // TILE_SIZE)
        top_tile = int(y // TILE_SIZE)
        bottom_tile = int((y + height - 1) // TILE_SIZE)
        
        for tile_x in range(left_tile, right_tile + 1):
            for tile_y in range(top_tile, bottom_tile + 1):
                if tile_x >= 0 and tile_y >= 0:  # 負の座標を除外
                    tile = self.map_data.get((tile_x, tile_y), EMPTY)
                    if tile == GROUND or tile == OBSTACLE:
                        return True
        return False

    def check_death_collision(self, x, y, width, height):
        """死亡ブロックとの当たり判定をチェック"""
        left_tile = int(x // TILE_SIZE)
        right_tile = int((x + width - 1) // TILE_SIZE)
        top_tile = int(y // TILE_SIZE)
        bottom_tile = int((y + height - 1) // TILE_SIZE)
        
        for tile_x in range(left_tile, right_tile + 1):
            for tile_y in range(top_tile, bottom_tile + 1):
                if tile_x >= 0 and tile_y >= 0:
                    tile = self.map_data.get((tile_x, tile_y), EMPTY)
                    if tile == DEATH_BLOCK:
                        return True
        return False





pygame.init() 

WIDTH = 1920 
HEIGHT = 1080

screen = pygame.display.set_mode((WIDTH, HEIGHT)) 
pygame.display.set_caption("Mario Game")
clock = pygame.time.Clock()
running = True

# フォント設定（距離表示用）- 日本語対応
try:
    # 日本語フォントを使用（Linux対応）
    font = pygame.font.Font("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 36)
except:
    try:
        # 別の日本語フォント
        font = pygame.font.Font("/usr/share/fonts/truetype/takao-gothic/TakaoPGothic.ttf", 36)
    except:
        # システムデフォルト（日本語非対応の場合あり）
        font = pygame.font.Font(None, 36)

player = Player()
game_map = Map()
game_over = False
last_distance = 0  # 最後にゲームオーバーになったときの距離
all_time_max_distance = 0  # 全ゲーム通しての最高記録
is_new_record = False  # 記録更新フラグ

# マイルストーン表示用の変数
milestone_message = ""  # 表示するメッセージ
milestone_timer = 0  # メッセージ表示タイマー（フレーム数）
last_milestone = 0  # 最後に表示したマイルストーン距離

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        # ゲームオーバー中の入力処理
        if game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:  # エンターキー
                # 新しいマップを生成
                game_map = Map()
                
                # プレイヤーをリセット
                player = Player()
                # 最高記録を引き継ぐ
                player.max_distance = all_time_max_distance
                game_over = False
    
    # ゲームオーバー中はゲームを一時停止
    if not game_over:
        is_dead = player.update(game_map)
        
        # 敵キャラの更新
        for enemy in game_map.enemies:
            enemy.update()
        
        # プレイヤーとアイテムの当たり判定
        for item in game_map.items:
            if item.active and (player.x < item.x + item.width and
                player.x + player.width > item.x and
                player.y < item.y + item.height and
                player.y + player.height > item.y):
                # アイテムを取得
                item.active = False
                # ブーストを発動
                player.boost_active = True
                player.boost_start_x = player.x
                player.boost_distance = 10000  # 10000px先まで高速移動
        
        # ブースト中の処理
        if player.boost_active:
            # 高速で右に移動
            player.x += 30  # 通常の約2.5倍の速度
            # 浮遊状態
            player.y -= 2  # ゆっくり上昇
            player.velocity_y = 0
            player.on_ground = False
            
            # ブースト中はカメラを即座に追従させる
            game_map.camera_x = player.x - 300
            if game_map.camera_x < 0:
                game_map.camera_x = 0
            
            # ブースト距離に達したら終了
            if player.x >= player.boost_start_x + player.boost_distance:
                player.boost_active = False
                # ブースト終了後は通常の物理演算に戻る
                # velocity_yはブースト中に0になっているので、重力が働き始める
                player.on_ground = False
        
        # プレイヤーと敵の当たり判定（ブースト中は無効）
        if not player.boost_active:
            for enemy in game_map.enemies:
                if (player.x < enemy.x + enemy.width and
                    player.x + player.width > enemy.x and
                    player.y < enemy.y + enemy.height and
                    player.y + player.height > enemy.y):
                    is_dead = True
                    break
        
        # マイルストーンチェック（10000メートルごと）
        current_distance = int(player.get_current_distance())
        current_milestone = (current_distance // 10000) * 10000
        
        if current_milestone > last_milestone and current_milestone > 0:
            # 新しいマイルストーンに到達
            milestone_message = f"{current_milestone}メートル突破！"
            milestone_timer = 180  # 3秒間表示（60fps * 3）
            last_milestone = current_milestone
        
        if is_dead:
            # ゲームオーバー処理
            last_distance = int(player.get_current_distance())
            current_max = int(player.get_max_distance())
            
            # 全ゲーム通しての最高記録を更新
            if current_max > all_time_max_distance:
                is_new_record = True
                all_time_max_distance = current_max
            else:
                is_new_record = False
            
            game_over = True
            # ゲームオーバー時はマイルストーンをリセット
            last_milestone = 0
            milestone_timer = 0
        game_map.update_camera(player.x)  # カメラをプレイヤーに追従させる
    
    # 空のグラデーション背景を描画（自然な水色）
    for y in range(HEIGHT):
        # 上部（明るい水色）から下部（薄い水色）へのグラデーション
        ratio = y / HEIGHT
        red_intensity = int(135 + (ratio * 38))    # 135から173へ
        green_intensity = int(206 + (ratio * 10))  # 206から216へ
        blue_intensity = int(250 - (ratio * 20))   # 250から230へ
        color = (red_intensity, green_intensity, blue_intensity)  # 自然な水色のグラデーション
        pygame.draw.line(screen, color, (0, y), (WIDTH, y))
    
    # 背景の山を描画（パララックス効果）
    def draw_mountain(screen_x, base_y, width, height, color):
        """山を描画する関数"""
        # 三角形で山を表現
        peak_x = screen_x + width // 2
        peak_y = base_y - height
        left_x = screen_x
        right_x = screen_x + width
        
        points = [
            (left_x, base_y),
            (peak_x, peak_y),
            (right_x, base_y)
        ]
        pygame.draw.polygon(screen, color, points)
    
    # 遠景の山（カメラの20%でパララックス）
    mountain_offset = int(game_map.camera_x * 0.2)
    mountain_base_y = HEIGHT  # 画面の一番下に配置
    
    # 山のパターン定義
    mountain_patterns = [
        (300, 500, (34, 139, 34)),     # 大きな山（森林緑）
        (250, 450, (50, 155, 50)),     # 中くらいの山（明るい緑）
        (280, 520, (40, 130, 40)),     # 山（少し暗い緑）
        (240, 480, (45, 145, 45)),     # 山
        (290, 500, (38, 135, 38)),     # 遠くの山
    ]
    
    # 山のパターンサイクルの幅
    pattern_width = 2500
    
    # カメラ位置に基づいて山を無限にループ描画
    start_cycle = int((mountain_offset - 500) // pattern_width)
    end_cycle = int((mountain_offset + WIDTH + 500) // pattern_width) + 1
    
    for cycle in range(start_cycle, end_cycle):
        for i, (height, width, color) in enumerate(mountain_patterns):
            # 各サイクル内での山の基準位置
            base_x = cycle * pattern_width + i * 500
            
            # パララックススクロールを適用
            screen_x = base_x - mountain_offset
            
            # 画面内または近くにある場合のみ描画
            if screen_x + width > -200 and screen_x < WIDTH + 200:
                draw_mountain(screen_x, mountain_base_y, width, height, color)
    
    # 雲を描画（パララックス効果なしで確実に表示）
    def draw_cloud(screen_x, y, size=1.0):
        """雲を描画する関数（画面座標で直接描画）"""
        cloud_x = int(screen_x)
        cloud_y = int(y)
        base_size = int(30 * size)
        
        # 雲の色（白）
        cloud_color = (255, 255, 255)
        
        # 複数の円で雲を表現
        pygame.draw.circle(screen, cloud_color, (cloud_x, cloud_y), base_size)
        pygame.draw.circle(screen, cloud_color, (cloud_x + int(25 * size), cloud_y), int(25 * size))
        pygame.draw.circle(screen, cloud_color, (cloud_x - int(20 * size), cloud_y), int(20 * size))
        pygame.draw.circle(screen, cloud_color, (cloud_x + int(40 * size), cloud_y + int(5 * size)), int(18 * size))
        pygame.draw.circle(screen, cloud_color, (cloud_x - int(15 * size), cloud_y + int(8 * size)), int(15 * size))
    
    # 雲を確実に表示（画面座標で直接配置）
    # 画面全体に適度に雲を配置
    for i in range(3):  # 3個の雲で適度な密度
        # 画面座標で雲を配置
        cloud_screen_x = i * 300 + 100  # 300px間隔で画面に配置
        cloud_y = 60 + (i * 25) % 35  # Y位置にバリエーション
        cloud_size = 0.8 + (i % 3) * 0.2  # サイズにバリエーション
        
        # 雲を直接描画
        draw_cloud(cloud_screen_x, cloud_y, cloud_size)
    
    y_offset = HEIGHT - (game_map.map_height * TILE_SIZE)
    game_map.draw(screen)
    
    # アイテムの描画
    for item in game_map.items:
        item.draw(screen, game_map.camera_x, y_offset)
    
    # 敵キャラの描画
    for enemy in game_map.enemies:
        enemy.draw(screen, game_map.camera_x, y_offset)
    
    player.draw(screen, game_map.camera_x, y_offset)  # カメラオフセットとy_offsetを渡す
    
    # ゲームオーバー画面の表示
    if game_over:
        # 半透明の黒い背景
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        # ゲームオーバーテキスト
        game_over_font = pygame.font.Font(font.get_fonts()[0] if hasattr(font, 'get_fonts') else None, 72)
        try:
            game_over_font = pygame.font.Font("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 72)
        except:
            try:
                game_over_font = pygame.font.Font("/usr/share/fonts/truetype/takao-gothic/TakaoPGothic.ttf", 72)
            except:
                game_over_font = pygame.font.Font(None, 72)
        
        # 記録更新の場合と通常の場合で表示を変える
        if is_new_record:
            # 「記録更新！」の表示（ゲームオーバーは表示しない）
            record_text = game_over_font.render("記録更新！", True, (255, 215, 0))  # ゴールド色
            record_rect = record_text.get_rect(center=(WIDTH // 2, HEIGHT // 3))
            screen.blit(record_text, record_rect)
        else:
            # 通常は「ゲームオーバー」を表示
            game_over_text = game_over_font.render("ゲームオーバー", True, (255, 0, 0))
            text_rect = game_over_text.get_rect(center=(WIDTH // 2, HEIGHT // 3))
            screen.blit(game_over_text, text_rect)
        
        # 到達距離
        distance_text = font.render(f"到達距離: {last_distance}m", True, (255, 255, 255))
        distance_rect = distance_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 80))
        screen.blit(distance_text, distance_rect)
        
        # 記録更新の場合は新記録として表示
        if is_new_record:
            new_text = font.render(f"新記録: {int(player.get_max_distance())}m", True, (255, 215, 0))
            new_rect = new_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
            screen.blit(new_text, new_rect)
        else:
            # 通常は最高記録のみ表示
            max_text = font.render(f"最高記録: {all_time_max_distance}m", True, (255, 255, 0))
            max_rect = max_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
            screen.blit(max_text, max_rect)
        
        # 再スタートメッセージ
        restart_text = font.render("エンターキーを押して再スタート", True, (255, 255, 255))
        restart_rect = restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 100))
        screen.blit(restart_text, restart_rect)
    else:
        # 通常のゲーム中の距離表示
        current_distance = int(player.get_current_distance())
        max_distance = int(player.get_max_distance())
        
        # 現在の距離を表示
        distance_text = font.render(f"距離: {current_distance}m", True, (0, 0, 0))
        screen.blit(distance_text, (10, 10))
        
        # 最大距離を表示
        max_text = font.render(f"最高記録: {max_distance}m", True, (0, 0, 0))
        screen.blit(max_text, (10, 50))
        
        # マイルストーンメッセージの表示
        if milestone_timer > 0:
            # 大きなフォントでマイルストーンメッセージを表示
            milestone_font = pygame.font.Font(font.get_fonts()[0] if hasattr(font, 'get_fonts') else None, 72)
            try:
                milestone_font = pygame.font.Font("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 72)
            except:
                try:
                    milestone_font = pygame.font.Font("/usr/share/fonts/truetype/takao-gothic/TakaoPGothic.ttf", 72)
                except:
                    milestone_font = pygame.font.Font(None, 72)
            
            # メッセージを画面上部に表示
            milestone_text = milestone_font.render(milestone_message, True, (255, 215, 0))  # ゴールド色
            milestone_rect = milestone_text.get_rect(center=(WIDTH // 2, HEIGHT // 5))
            
            # 半透明の背景を追加
            bg_surface = pygame.Surface((milestone_rect.width + 40, milestone_rect.height + 20))
            bg_surface.set_alpha(150)
            bg_surface.fill((0, 0, 0))
            bg_rect = bg_surface.get_rect(center=(WIDTH // 2, HEIGHT // 5))
            screen.blit(bg_surface, bg_rect)
            
            # テキストを表示
            screen.blit(milestone_text, milestone_rect)
            
            # タイマーを減らす
            milestone_timer -= 1
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
