from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from bot.database import Database
from bot.keyboards import gender_kb, activity_kb, goal_kb, main_menu_kb, add_food_kb
from bot.utils import calculate_bmr, calculate_tdee, calculate_goal_calories, calculate_macros
from bot.config import ADMIN_ID

router = Router()
db = Database()


class Onboarding(StatesGroup):
    gender = State()
    age = State()
    weight = State()
    height = State()
    activity = State()
    goal = State()


@router.message(F.text == "/start")
async def cmd_start(message: Message, state: FSMContext):
    user = await db.get_user(message.from_user.id)
    
    if user and user.get("calories"):
        await message.answer(
            "С возвращением! Что будем делать?",
            reply_markup=main_menu_kb()
        )
        return
    if not user:
        await db.create_user(message.from_user.id)
    await state.set_state(Onboarding.gender)
    await message.answer(
        "Привет! Я помогу следить за питанием. Давай настроим твой профиль.\n\nВыбери пол:",
        reply_markup=gender_kb()
    )


@router.callback_query(Onboarding.gender, F.data.startswith("gender_"))
async def process_gender(callback: CallbackQuery, state: FSMContext):
    gender = callback.data.split("_")[1]
    await state.update_data(gender=gender)
    await state.set_state(Onboarding.age)
    await callback.message.edit_text("Сколько тебе лет?")
    await callback.answer()


@router.message(Onboarding.age, F.text.regexp(r"^\d+$"))
async def process_age(message: Message, state: FSMContext):
    await state.update_data(age=int(message.text))
    await state.set_state(Onboarding.weight)
    await message.answer("Какой у тебя текущий вес (в кг)?")


@router.message(Onboarding.weight, F.text.regexp(r"^\d+(\.\d+)?$"))
async def process_weight(message: Message, state: FSMContext):
    await state.update_data(weight=float(message.text))
    await state.set_state(Onboarding.height)
    await message.answer("Какой у тебя рост (в см)?")


@router.message(Onboarding.height, F.text.regexp(r"^\d+(\.\d+)?$"))
async def process_height(message: Message, state: FSMContext):
    await state.update_data(height=float(message.text))
    await state.set_state(Onboarding.activity)
    await message.answer("Какой у тебя уровень активности?", reply_markup=activity_kb())


@router.callback_query(Onboarding.activity, F.data.startswith("activity_"))
async def process_activity(callback: CallbackQuery, state: FSMContext):
    activity = callback.data.split("_")[1]
    await state.update_data(activity=activity)
    await state.set_state(Onboarding.goal)
    await callback.message.edit_text("Какая твоя цель?", reply_markup=goal_kb())
    await callback.answer()


@router.callback_query(Onboarding.goal, F.data.startswith("goal_"))
async def process_goal(callback: CallbackQuery, state: FSMContext):
    goal = callback.data.split("_")[1]
    data = await state.get_data()
    bmr = calculate_bmr(data["gender"], data["weight"], data["height"], data["age"])
    tdee = calculate_tdee(bmr, data["activity"])
    calories = calculate_goal_calories(tdee, goal)
    protein, fat, carbs = calculate_macros(calories, goal)
    await db.update_user_profile(
        callback.from_user.id,
        gender=data["gender"],
        age=data["age"],
        weight=data["weight"],
        height=data["height"],
        activity_level=data["activity"],
        goal=goal,
        calories=calories,
        protein=protein,
        fat=fat,
        carbs=carbs
    )
    await state.clear()
    await callback.message.edit_text(
        f"✅ Профиль создан!\n\n"
        f"📊 Твоя суточная норма:\n"
        f"🔥 Калории: {calories} ккал\n"
        f"🥩 Белки: {protein} г\n"
        f"🥑 Жиры: {fat} г\n"
        f"🍞 Углеводы: {carbs} г\n\n"
        f"Теперь можешь добавлять еду и следить за статистикой!",
        reply_markup=main_menu_kb()
    )
    await callback.answer()

    # Уведомление администратору о новом пользователе
    if ADMIN_ID:
        try:
            await callback.bot.send_message(
                chat_id=ADMIN_ID,
                text=f"🆕 <b>Новый пользователь!</b>\n\n"
                     f"👤 ID: <code>{callback.from_user.id}</code>\n"
                     f"📛 Имя: {callback.from_user.full_name}\n"
                     f"🔗 Username: @{callback.from_user.username or 'нет'}\n\n"
                     f"📊 Параметры:\n"
                     f"• Пол: {'Мужской' if data['gender'] == 'male' else 'Женский'}\n"
                     f"• Возраст: {data['age']} лет\n"
                     f"• Вес: {data['weight']} кг\n"
                     f"• Рост: {data['height']} см\n"
                     f"• Активность: {data['activity']}\n"
                     f"• Цель: {goal}\n\n"
                     f"🔥 Норма: {calories} ккал",
                parse_mode="HTML"
            )
        except Exception as e:
            pass  # Игнорируем ошибки отправки (админ не запустил бота)


@router.callback_query(F.data == "reset_profile")
async def reset_profile(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await db.reset_user(callback.from_user.id)
    await callback.message.edit_text(
        "🗑 <b>Данные сброшены!</b>\n\n"
        "Давай заполним профиль заново.",
        parse_mode="HTML"
    )
    # Запускаем онбординг заново
    await db.create_user(callback.from_user.id)
    await state.set_state(Onboarding.gender)
    await callback.message.answer(
        "Выбери пол:",
        reply_markup=gender_kb()
    )
    await callback.answer()



