import telebot
from telebot import types
import random

TOKEN = "8300902532:AAGYq2F1PdETITz00ktm1qwQbclXXl9Mz-o"

id_list = []

player_data = {
    "user_id_1": {"field": [[], [], [], [], [], [], [], []], "ships": 0, "message_id": 0, "opponent": None,
    "bot_field": [[], [], [], [], [], [], [], []], "bot_ships": 0},
    "user_id_2": {"field": [[], [], [], [], [], [], [], []], "ships": 0, "message_id": 0, "opponent": None,
    "bot_field": [[], [], [], [], [], [], [], []], "bot_ships": 0}
}

play_mode = ""

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=["start"])
def handle_start(message):
    bot.send_message(message.chat.id, "Это бот для игры в \"Морской бой!\"")

def create_keyboard(message, field, is_bot_field=False):
    keyboard = types.InlineKeyboardMarkup(row_width=8)
    if not is_bot_field:
        for i in range (0, 8):
            keyboard.add(*[types.InlineKeyboardButton(field[i][j], callback_data=f"Cell_{j}_{i}") for j in range(8)])
    else:
        for i in range(0, 8):
            keyboard.add(*[types.InlineKeyboardButton(player_data[message.chat.id]["bot_field"][i][j],
            callback_data=f"Attack_{j}_{i}") for j in range(8)])

    return keyboard

@bot.message_handler(commands=["field_players"])
def create_field_players(message):
    global id_list
    global player_data
    global play_mode
    keyboard = create_keyboard(message, player_data[call.message.chat.id]["field"])
    player_id = message.chat.id
    id_list.append(player_id)
    if len(id_list) == 1:
        bot.send_message(message.chat.id, "Пожалуйста, подождите...")
    if len(id_list) == 2:
        for i in range(0, 2):
            bots_message = bot.send_message(id_list[i], "Поле игры: ", reply_markup=keyboard)
            player_data[id_list[i]]["message_id"] = bots_message.message_id
        play_mode = "players"

def field(message):
    global player_data
    player_data[message.chat.id] = {"field": [["#", "#", "#", "#", "#", "#", "#", "#"] for i in range(0, 8)], "ships": 0,
                                    "message_id": message.message_id, "opponent": None,
                                    "bot_field": [["#", "#", "#", "#", "#", "#", "#", "#"] for i in range(0, 8)],
                                    "bot_ships": 0}

def move_bot(message):
    attack_x = random.randint(0, 7)
    attack_y = random.randint(0, 7)
    if player_data[message.chat.id]["field"][attack_y][attack_x] == "🚢":
        bot.send_message(message.chat.id, f"Бот попал в ваш корабль на {attack_y},{attack_x}")
        player_data[message.chat.id]["field"][attack_y][attack_x] = "X"
        player_data[message.chat.id]["ships"] -= 1
    else:
        bot.send_message(message.chat.id, f"Бот промахнулся на {attack_y},{attack_x}")
        player_data[message.chat.id]["field"][attack_y][attack_x] = "-"
    # bot.edit_message_text("Поле игры: ", message.chat.id, player_data[message.chat.id]["message_id"],
    # reply_markup=create_keyboard(message, player_data[message.chat.id]["field"], False))


def create_field_for_bot(message):
    while player_data[message.chat.id]["bot_ships"] < 10:
        print(1)
        bot_move_x = random.randint(0, 7)
        bot_move_y = random.randint(0, 7)
        if player_data[message.chat.id]["bot_field"][bot_move_y][bot_move_x] not in ("🚢"):
            player_data[message.chat.id]["bot_field"][bot_move_y][bot_move_x] = "🚢"
            player_data[message.chat.id]["bot_ships"] += 1
            if player_data[message.chat.id]["bot_ships"] == 10:
                bot.send_message(message.chat.id, "Поле бота: ", reply_markup=create_keyboard(message,
                player_data[message.chat.id]["bot_field"], True))
                break

@bot.message_handler(commands=["field_bot"])
def create_field_bot(message):
    global play_mode
    global player_data
    field(message)
    keyboard = create_keyboard(message, player_data[message.chat.id]["field"])
    bot.send_message(message.chat.id, "Поле игры: ", reply_markup=keyboard)
    player_data[message.chat.id]["ships"] = 0
    play_mode = "bot"

def player_attack(message, guess_x, guess_y):
    if player_data[message.chat.id]["bot_field"][guess_y][guess_x] == "🚢":
        bot.send_message(message.chat.id, f"Вы попали в корабль на {guess_y},{guess_x}")
        player_data[message.chat.id]["bot_field"][guess_y][guess_x] = "X"
        player_data[message.chat.id]["bot_ships"] -= 1
    else:
        bot.send_message(message.chat.id, f"Вы промахнулись на {guess_y},{guess_x}")
        player_data[message.chat.id]["bot_field"][guess_y][guess_x] = "-"
    bot.edit_message_text("Поле бота: ", message.chat.id, player_data[message.chat.id]["message_id"],
    reply_markup=create_keyboard(message, player_data[message.chat.id]["bot_field"], True))

@bot.callback_query_handler(func=lambda call: True)
def handle_field(call):
    global player_data
    if "Cell" in call.data:
        coord = call.data.split("_")
        x = coord[1]
        y = coord[2]
        if player_data[call.message.chat.id]["ships"] < 10:
            if player_data[call.message.chat.id]["field"][int(y)][int(x)] == "#":
                player_data[call.message.chat.id]["field"][int(y)][int(x)] = "🚢"
                player_data[call.message.chat.id]["ships"] += 1
                bot.edit_message_text("Поле игры: ", call.message.chat.id,
                        call.message.message_id, reply_markup=create_keyboard(call.message, player_data[call.message.chat.id]["field"]))
        if player_data[call.message.chat.id]["ships"] == 10 and play_mode == "bot":
            create_field_for_bot(call.message)
    if "Attack" in call.data:
        print(call.data)
        coord = call.data.split("_")
        x = coord[1]
        y = coord[2]
        player_attack(call.message, int(x), int(y))
        if player_data[call.message.chat.id]["bot_ships"] == 10 and play_mode == "bot":
            move_bot(call.message)

bot.polling()