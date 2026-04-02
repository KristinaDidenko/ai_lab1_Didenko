from tkinter import *
from tkinter import messagebox

class TicTacToe:
    def __init__(self):
        self.board = [' '] * 9
        self.player = 'X'
        self.computer = 'O'

        self.root = Tk()
        self.root.title("Хрестики-нулики")
        self.root.geometry('455x540')

        # Створюємо кнопки для клітинок
        self.buttons = []
        for i in range(9):
            self.buttons.append(Button(self.root, text=' ', width=7, height=3, font=('Courier New', 25, 'bold'),
                                       command=lambda i=i: self.move(i), bg='#fcd9d9'))
            self.buttons[i].grid(row=i // 3, column=i % 3)

        # Кнопка "Грати знову" створюється один раз
        self.play_again_btn = Button(self.root, text="Грати знову", font=('Courier New', 13), 
                                     bg='#f2bbbb', width=12, height=2, command=self.restart)
        self.play_again_btn.grid(row=4, column=0, columnspan=3, pady=20)
        self.play_again_btn.grid_remove()  # ховаємо кнопку до кінця гри

        self.root.mainloop()

    def move(self, index):
        if self.board[index] == ' ':
            self.board[index] = self.player
            self.buttons[index].config(text=self.player, state=DISABLED)
            if self.check_winner(self.board, self.player):
                self.game_over("Вітаємо, ви виграли!")
            elif self.check_tie(self.board):
                self.game_over("Нічия!")
            else:
                self.computer_move()

    def computer_move(self):
        best_score = -float('inf')
        best_move = None
        for i in range(9):
            if self.board[i] == ' ':
                self.board[i] = self.computer
                score = self.minimax(self.board, False)
                self.board[i] = ' '
                if score > best_score:
                    best_score = score
                    best_move = i
        self.board[best_move] = self.computer
        self.buttons[best_move].config(text=self.computer, state=DISABLED)
        if self.check_winner(self.board, self.computer):
            self.game_over("Комп'ютер виграв!")
        elif self.check_tie(self.board):
            self.game_over("Нічия!")

    def minimax(self, board, maximizing_player):
        if self.check_winner(board, self.computer):
            return 1
        elif self.check_winner(board, self.player):
            return -1
        elif self.check_tie(board):
            return 0

        if maximizing_player:
            best_score = -float('inf')
            for i in range(9):
                if board[i] == ' ':
                    board[i] = self.computer
                    score = self.minimax(board, False)-0.4
                    board[i] = ' '
                    best_score = max(score, best_score)
            return best_score
        else:
            best_score = float('inf')
            for i in range(9):
                if board[i] == ' ':
                    board[i] = self.player
                    score = self.minimax(board, True)
                    board[i] = ' '
                    best_score = min(score, best_score)
            return best_score

    def check_winner(self, board, player):
        win = ((0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6))
        return any(board[a]==board[b]==board[c]==player for a,b,c in win)

    def check_tie(self, board):
        return all(x != ' ' for x in board)

    def game_over(self, message):
        for button in self.buttons:
            button.config(state=DISABLED)
        print(f"Результат гри: {message}")
        messagebox.showinfo("Кінець гри", message)
        # Показуємо кнопку "Грати знову"
        self.play_again_btn.grid()

    def restart(self):
        self.board = [' '] * 9
        self.player = 'X'
        self.computer = 'O'
        for i in range(9):
            self.buttons[i].config(text=' ', state=NORMAL)
        # Ховаємо кнопку до кінця гри
        self.play_again_btn.grid_remove()

# Запуск гри
game = TicTacToe()