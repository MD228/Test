import sys
import os
import pymysql
from PyQt6 import uic
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import *
class DetailWindow(QDialog):
    def __init__(self):
        super().__init__()
        uic.loadUi("detail.ui", self)
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("main.ui", self)

        self.container = QWidget()
        self.layout = QGridLayout(self.container)
        self.layout.setSpacing(5)
        self.layout.setContentsMargins(5, 5, 5, 5)
        self.scrollArea.setWidget(self.container)
        self.lineSearch.textChanged.connect(self.load_cards)
        self.load_cards()
    def connect_db(self):
        return pymysql.connect(
            host="localhost",
            user="root",
            password="root",
            database="db1"
        )
    def clear_cards(self):
        while self.layout.count():
            item = self.layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
    def load_cards(self):
        self.clear_cards()
        text = self.lineSearch.text().strip()
        con = self.connect_db()
        cur = con.cursor()
        if text:
            cur.execute("""
                SELECT items.title, items.image_path, items.base_price
                FROM items
                JOIN categories ON items.category_id = categories.id
                WHERE items.title LIKE %s OR categories.name LIKE %s
            """, (f"%{text}%", f"%{text}%"))
        else:
            cur.execute("""
                SELECT title, image_path, base_price
                FROM items
            """)
        cards = cur.fetchall()
        cur.close()
        con.close()
        for i, card_data in enumerate(cards):
            title, image_path, price = card_data
            card = QWidget()
            uic.loadUi("card.ui", card)
            card.lblTitle.setText(str(title))
            card.lblPrice.setText(str(price) + " р.")
            if image_path and os.path.exists(image_path):
                pixmap = QPixmap(image_path)
                pixmap = pixmap.scaled(
                    220,
                    120,
                    Qt.AspectRatioMode.KeepAspectRatio
                )
                card.lblImage.setPixmap(pixmap)
            else:
                card.lblImage.setText("ФОТО")
            card.mouseDoubleClickEvent = self.open_detail
            row = i // 3
            column = i % 3
            self.layout.addWidget(card, row, column)
    def open_detail(self, event):
        self.detail = DetailWindow()
        self.detail.show()
app = QApplication(sys.argv)
window = MainWindow()
window.show()
sys.exit(app.exec())

