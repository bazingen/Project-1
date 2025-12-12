from __future__ import annotations
import csv
from PyQt6.QtWidgets import QMainWindow, QLineEdit
from gui import Ui_mainWindow


class MainWindow(QMainWindow):
    """
    A class to manage the Grades GUI application
    """

    def __init__(self) -> None:
        """
        Method to initializes the main window
        """
        super().__init__()
        self.ui: Ui_mainWindow = Ui_mainWindow()
        self.ui.setupUi(self)

        self.score_inputs: list[QLineEdit] = []
        self.stage: str = "user_input"

        self.ui.button_submit.clicked.connect(self.process_submit)

    def validate_name(self) -> str:
        """
        Method to validate the student name
        :return: The student name
        """
        name: str = self.ui.input_name.text().strip()
        if not name:
            raise ValueError("Name can't be empty.")
        return name

    def validate_attempt_count(self) -> int:
        """
        Method to validate the number of score attempts
        :return: The number of attempts
        """
        text: str = self.ui.input_number.text().strip()
        if not text:
            raise ValueError("Enter number of attempts")

        try:
            count: int = int(text)
        except ValueError:
            raise ValueError("Must be a whole number")

        if not (1 <= count <= 4):
            raise ValueError("Must be between 1-4")
        return count

    def clear_score_inputs(self) -> None:
        """
        Method to remove score input boxes
        """
        for edit in self.score_inputs:
            self.ui.verticalLayout.removeWidget(edit)
            edit.deleteLater()
        self.score_inputs.clear()

    def create_score_inputs(self, count: int) -> None:
        """
        Method to create score input boxes
        :param count: The number of score inputs to create
        """
        self.clear_score_inputs()

        for i in range(count):
            edit: QLineEdit = QLineEdit()
            edit.setPlaceholderText(f"Score {i+1}")
            self.ui.verticalLayout.addWidget(edit)
            self.score_inputs.append(edit)

    def process_submit(self) -> None:
        """
        Method to handle the submit button
        """
        try:
            if self.stage == "user_input":
                self.handle_user_input()
            else:
                self.handle_score_input()
        except ValueError as err:
            self.show_message(str(err), "red")

    def handle_user_input(self) -> None:
        """
        Method to process the initial user inputs
        """
        name: str = self.validate_name()
        count: int = self.validate_attempt_count()

        self.create_score_inputs(count)

        self.stage = "input_scores"
        self.ui.button_submit.setText("Submit")

        self.show_message(f"Enter {count} score(s)", "white")

    def handle_score_input(self) -> None:
        """
        Method to process score inputs
        """
        name: str = self.validate_name()
        scores: list[float] = [] 

        for edit in self.score_inputs:
            text: str = edit.text().strip()
            if not text:
                raise ValueError("Score cannot be empty.")

            try:
                val: float = float(text)
            except ValueError:
                raise ValueError("Score must be a number.")

            if not (0 <= val <= 100):
                raise ValueError("Score must be 0-100.")

            scores.append(val)

        avg: float = sum(scores) / len(scores)

        self.write_csv(name, scores, avg)

        self.show_message("Submitted!", "green")

        self.stage = "user_input"
        self.ui.button_submit.setText("Submit")
        self.clear_score_inputs()

    def write_csv(self, name: str, scores: list[float], avg: float) -> None:
        """
        Method to append the student's results to the CSV file
        :param name: The student's name
        :param scores: List of score values
        :param avg: The calculated average score
        """
        row: list = [name]

        for i in range(4):
            row.append(scores[i] if i < len(scores) else "")

        row.append(avg)

        with open("scores.csv", "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(row)

    def show_message(self, msg: str, color: str = "black") -> None:
        """
        Method to display a message at the bottom
        :param msg: The message text to display
        :param color: The color to use for the message text
        """
        self.ui.bottom.setText(msg)
        self.ui.bottom.setStyleSheet(f"color: {color};")