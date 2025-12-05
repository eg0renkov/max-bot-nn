"""
FSM (Finite State Machine) - управление состояниями пользователей
Хранит текущее состояние каждого пользователя в памяти
"""
from typing import Dict, Optional
from models import State, UserData, UserState


class StateManager:
    """Менеджер состояний пользователей"""

    def __init__(self):
        # Словарь {user_id: UserState}
        self.user_states: Dict[str, UserState] = {}
        # Словарь {user_id: UserData}
        self.user_data: Dict[str, UserData] = {}

    def get_state(self, user_id: str) -> State:
        """
        Получить текущее состояние пользователя
        Если пользователь новый, возвращает START
        """
        if user_id not in self.user_states:
            return State.START
        return self.user_states[user_id].state

    def set_state(self, user_id: str, state: State) -> None:
        """Установить состояние пользователя"""
        if user_id in self.user_states:
            self.user_states[user_id].state = state
        else:
            # Создаем новое состояние
            user_data = self.get_data(user_id)
            self.user_states[user_id] = UserState(
                user_id=user_id,
                state=state,
                data=user_data
            )

    def get_data(self, user_id: str) -> UserData:
        """Получить данные пользователя"""
        if user_id not in self.user_data:
            self.user_data[user_id] = UserData(user_id=user_id)
        return self.user_data[user_id]

    def update_data(self, user_id: str, **kwargs) -> None:
        """Обновить данные пользователя"""
        data = self.get_data(user_id)
        for key, value in kwargs.items():
            if hasattr(data, key):
                setattr(data, key, value)

    def reset_user(self, user_id: str) -> None:
        """Сбросить состояние и данные пользователя"""
        if user_id in self.user_states:
            del self.user_states[user_id]
        if user_id in self.user_data:
            del self.user_data[user_id]

    def is_user_active(self, user_id: str) -> bool:
        """Проверить, есть ли активная сессия у пользователя"""
        return user_id in self.user_states


# Глобальный экземпляр менеджера состояний
state_manager = StateManager()
