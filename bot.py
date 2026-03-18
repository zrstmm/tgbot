import asyncio
import os
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# Настраиваем логирование
logging.basicConfig(level=logging.INFO)

# Загружаем переменные окружения
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN or TOKEN == "ТВОЙ_ТОКЕН_ЗДЕСЬ":
    raise ValueError("Пожалуйста, добавьте BOT_TOKEN в файл .env")

# Инициализируем бота и диспетчер
bot = Bot(token=TOKEN)
dp = Dispatcher()

# Класс User согласно заданию
class User:
    def __init__(self, user_id: int, name: str, address: str):
        self.user_id = user_id
        self.name = name
        self.address = address
        
    def __repr__(self):
        return f"User(user_id={self.user_id}, name='{self.name}', address='{self.address}')"

# Словарь для хранения данных: {user_id: User_object}
user_db = {}

# Состояния для пошагового опроса
class UserRegistration(StatesGroup):
    waiting_for_name = State()
    waiting_for_address = State()

@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await message.answer("Привет! Подскажи, как тебя зовут?")
    await state.set_state(UserRegistration.waiting_for_name)

@dp.message(UserRegistration.waiting_for_name)
async def process_name(message: Message, state: FSMContext):
    # Сохраняем имя во временное хранилище FSM
    await state.update_data(name=message.text)
    
    await message.answer("Отлично! Теперь напиши свой адрес:")
    await state.set_state(UserRegistration.waiting_for_address)

@dp.message(UserRegistration.waiting_for_address)
async def process_address(message: Message, state: FSMContext):
    # Получаем сохраненное имя
    data = await state.get_data()
    name = data['name']
    
    # Получаем адрес из текущего сообщения
    address = message.text
    user_id = message.from_user.id
    
    # Создаем объект User и сохраням в словарь
    user_db[user_id] = User(user_id=user_id, name=name, address=address)
    
    await message.answer(f"Спасибо, {name}! Твои данные успешно сохранены.\nАдрес: {address}")
    
    # Очищаем состояние
    await state.clear()
    
    # Для отладки (выводит базу в консоль терминала)
    logging.info(f"Текущая база данных: {user_db}")

async def main():
    # Запускаем поллинг
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот остановлен")
