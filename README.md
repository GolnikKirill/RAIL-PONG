# 🏓 RAIL PONG

![Python](https://shields.io)
![Pygame](https://shields.io)
![License](https://shields.io)

Динамичная интерпретация классической аркады **Pong** на Python с использованием библиотеки **Pygame**, дополненная инерционной физикой, механикой рывка (Dash), процедурным 8-битным звуком и предиктивным ИИ.

> 🇬🇧 *Looking for English documentation? Scroll down or click the toggle below.*

<details>
<summary><b>🇬🇧 Read in English (Нажмите, чтобы открыть английскую версию)</b></summary>

<br>

### About the Project
**RAIL PONG** is a fast-paced reimagining of the classic **Pong** arcade game built with **Python** and **Pygame**. Unlike traditional clones, it features momentum-based paddle physics, a double-tap dash mechanic with an integrated charge indicator, procedural 8-bit audio synthesis, and a predictive AI opponent.

### ✨ Key Features
* **Momentum & Friction Physics:** Paddles accelerate smoothly, experience directional friction, and bounce elastically off screen boundaries (`restitution`) when moving above a speed threshold.
* **Dash Mechanic & Sprite-Integrated UI:** Double-tapping a movement key triggers a high-speed dash (`225 ms` window). The cooldown progress is rendered dynamically inside the paddle sprite itself.
* **Predictive AI (`Enemy`):** Calculates ball arrival time (\(t = \Delta x / v_x\)) and its own braking distance (\(S = \frac{v^2}{2a}\)) to decelerate smoothly or trigger an emergency dash when needed.
* **Procedural & Pitched Audio:** 
  * Ball bounce, win, and lose sound effects are synthesized in real time as 8-bit square waves (`array` buffer, 44.1 kHz) without external audio files.
  * Paddle movement sounds are dynamically pitched across 6 variations (`0.88x` – `1.15x`) with playback intervals scaling with velocity.
* **Game Modes:** Single-player vs. AI (`[1]`) and local 2-player PvP (`[2]`).

### 🎮 Controls

| Action | Player 1 (Left) | Player 2 (Right) |
| :--- | :---: | :---: |
| **Move Up / Down** | `W` / `S` | `↑` / `↓` |
| **Dash** | Double-tap `W` or `S` | Double-tap `↑` or `↓` |
| **Restart (Game Over)** | `Space` | `Space` |
| **Exit** | `Esc` | `Esc` |

### 🚀 Installation & Running
1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd rail-pong
   ```
2. **Install dependencies:**
   ```bash
   pip install pygame
   ```
3. **Run the game:**
   ```bash
   python main.py
   ```

### 🗂️ Project Structure
* `main.py` — Application entry point.
* `game.py` — Main loop (`delta_time` capped at `0.05s`), state machine (`MENU`, `PLAYING`, `GAME_OVER`), scoring, and collision handling.
* `paddle.py` — Base `Paddle` class implementing acceleration, wall bounce physics, dash cooldowns, and dynamic sprite rendering.
* `player.py` — `Player` subclass handling keyboard input and double-tap detection.
* `enemy.py` — `Enemy` subclass implementing braking distance estimation and smart dash logic.
* `ball.py` — `Ball` class handling vector movement, angle deflection (up to ± 50°), speed scaling (`1.1x` per hit), and 8-bit sound generation.

</details>

---

## ✨ Особенности реализации (отличия от классики)

* **Инерционная физика ракеток:** Вместо мгновенного перемещения реализованы плавный разгон, торможение с учётом трения и упругий отскок от верхнего и нижнего краёв экрана при превышении пороговой скорости.
* **Механика рывка (Dash) и встроенный UI:** Двойное нажатие клавиши движения (окно `225 мс`) придаёт ракетке резкий импульс. Шкала перезарядки (5 сек для игрока, 3 сек для ИИ) отрисовывается непосредственно внутри спрайта ракетки.
* **Предиктивный ИИ (`Enemy`):** Бот вычисляет время подлёта мяча (\(t = \Delta x / v_x\)) и собственный тормозной путь (\(S = \frac{v^2}{2a}\)), чтобы вовремя замедляться без пролётов мимо мяча и прожимать рывок в критических ситуациях.
* **Процедурный и динамический звук:**
  * Звуки отскока, гола и победы синтезируются программно в реальном времени (8-битный меандр, 44 100 Гц) без использования сторонних аудиофайлов.
  * Звук движения ракетки нарезается в 6 вариантов с разной тональностью (`0.88x` – `1.15x`), а частота воспроизведения зависит от текущей скорости.
* **Два режима игры:** Одиночный против ИИ (`[1]`) и локальный PvP на одной клавиатуре (`[2]`).

---

## 🎮 Управление

| Действие | Игрок 1 (слева) | Игрок 2 (справа) |
| :--- | :---: | :---: |
| **Движение вверх / вниз** | `W` / `S` | `↑` / `↓` |
| **Рывок (Dash)** | Двойное нажатие `W` / `S` | Двойное нажатие `↑` / `↓` |
| **Сыграть снова (после матча)** | `Пробел` | `Пробел` |
| **Выход из игры** | `Esc` | `Esc` |

---

## 🚀 Установка и запуск

Требуется **Python 3.10+** и установленная библиотека **Pygame**.

1. **Клонируйте репозиторий:**
   ```bash
   git clone https://github.com
   cd rail-pong
   ```

2. **Установите Pygame:**
   ```bash
   pip install pygame
   ```

3. **Запустите игру:**
   ```bash
   python main.py
   ```

> **Примечание:** Для работы звуков движения ракеток в директории `sounds/` должны находиться файлы `moving.wav`, `moving2.wav` и `hit.wav`.

---

## 🗂️ Структура проекта

```text
rail-pong/
├── main.py        # Точка входа в приложение
├── game.py        # Игровой цикл (delta_time), машина состояний, коллизии и интерфейс
├── paddle.py      # Базовый класс ракетки: физика, отскоки, рывок и отрисовка заряда
├── player.py      # Управление игрока и детектор двойного нажатия
├── enemy.py       # Логика ИИ: расчёт тормозного пути и умный рывок
├── ball.py        # Векторная физика мяча, углы отражения и 8-битный синтез звука
└── sounds/        # Звуковые эффекты ракеток
```

---

## 📸 Скриншоты

> ![Main Menu / Главное Меню](screenshots/menu.png)
*Main Menu / Главное Меню*
---
> ![Vs enemy / Против бота ](screenshots/vs_enemy.png)
>*Vs enemy / Против бота*
---
> ![Win / Победа](screenshots/win.png)
>*Win / Победа]*