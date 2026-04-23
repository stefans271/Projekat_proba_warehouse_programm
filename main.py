import os, sys
import sqlite3
from datetime import datetime
from PyQt5.QtWidgets import *
DB_NAME = os.path.join(os.path.dirname(sys.executable), "magacin.db")


class MagacinApp(QWidget):
    def __init__(self):
        super().__init__()

        self.lang = "sr"
        self.conn = sqlite3.connect(DB_NAME)

        self.create_table()
        self.init_ui()
        self.load_data()
        self.set_language()

    def create_table(self):
        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS proizvodi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kategorija TEXT,
            proizvodjac TEXT,
            sifra TEXT,
            opis TEXT,
            dobavljac TEXT,
            komentar TEXT,
            masina TEXT,
            jedinica TEXT,
            kolicina INTEGER,
            minimum INTEGER,
            maksimum INTEGER,
            datum TEXT
        )
        """)

    def init_ui(self):
        main_layout = QVBoxLayout()

        # 🌍 Language
        self.btn_lang = QPushButton("EN")
        self.btn_lang.clicked.connect(self.switch_lang)
        main_layout.addWidget(self.btn_lang)

        # 🧾 Forma
        grid = QGridLayout()

        self.labels = {}
        self.inputs = {}

        fields = [
            "kategorija","proizvodjac","sifra","opis","dobavljac",
            "komentar","masina","jedinica","kolicina","minimum","maksimum"
        ]

        for i, field in enumerate(fields):
            self.labels[field] = QLabel()

            # ComboBox gde treba
            if field == "kategorija":
                self.inputs[field] = QComboBox()
                self.inputs[field].addItems(["Mehanički","Električni","Ostalo"])
            elif field == "jedinica":
                self.inputs[field] = QComboBox()
                self.inputs[field].addItems(["kom","kg","m"])
            else:
                self.inputs[field] = QLineEdit()

            grid.addWidget(self.labels[field], 0, i)
            grid.addWidget(self.inputs[field], 1, i)

        main_layout.addLayout(grid)

        # 🔘 Dugmad
        btn_layout = QHBoxLayout()

        self.btn_clear = QPushButton()
        self.btn_add = QPushButton()
        self.btn_delete = QPushButton()
        self.btn_search = QPushButton()

        self.btn_add.clicked.connect(self.add_data)
        self.btn_delete.clicked.connect(self.delete_data)
        self.btn_clear.clicked.connect(self.clear_fields)
        self.btn_search.clicked.connect(self.search_data)

        btn_layout.addWidget(self.btn_clear)
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_delete)

        # 💚 posebno dugme (kao na slici)
        self.btn_search.setStyleSheet("background-color: green; color: white; font-weight: bold;")
        btn_layout.addWidget(self.btn_search)

        main_layout.addLayout(btn_layout)

        # 📊 Tabela
        self.table = QTableWidget()
        self.table.setColumnCount(13)
        self.table.cellClicked.connect(self.load_selected_row)

        main_layout.addWidget(self.table)

        self.setLayout(main_layout)
        self.resize(1500, 600)

    # 🌍 JEZIK
    def switch_lang(self):
        self.lang = "en" if self.lang == "sr" else "sr"
        self.set_language()

    def set_language(self):
        if self.lang == "sr":
            self.setWindowTitle("Magacinski program")

            texts = {
                "kategorija":"Kategorija",
                "proizvodjac":"Proizvođač",
                "sifra":"Šifra dela",
                "opis":"Opis dela",
                "dobavljac":"Dobavljač",
                "komentar":"Komentar",
                "masina":"Mašina",
                "jedinica":"Jedinica",
                "kolicina":"Količina",
                "minimum":"Minimum",
                "maksimum":"Maksimum"
            }

            headers = ["ID","Kategorija","Proizvođač","Šifra","Opis",
                       "Dobavljač","Komentar","Mašina","Jedinica",
                       "Količina","Minimum","Maksimum","Datum"]

            self.btn_clear.setText("Obriši polja")
            self.btn_add.setText("Dodaj")
            self.btn_delete.setText("Izbriši")
            self.btn_search.setText("Pretraga magacina")
            self.btn_lang.setText("EN")

        else:
            self.setWindowTitle("Warehouse System")

            texts = {
                "kategorija":"Category",
                "proizvodjac":"Manufacturer",
                "sifra":"Part Code",
                "opis":"Description",
                "dobavljac":"Supplier",
                "komentar":"Comment",
                "masina":"Machine",
                "jedinica":"Unit",
                "kolicina":"Quantity",
                "minimum":"Minimum",
                "maksimum":"Maximum"
            }

            headers = ["ID","Category","Manufacturer","Code","Description",
                       "Supplier","Comment","Machine","Unit",
                       "Quantity","Min","Max","Date"]

            self.btn_clear.setText("Clear Fields")
            self.btn_add.setText("Add")
            self.btn_delete.setText("Delete")
            self.btn_search.setText("Search Warehouse")
            self.btn_lang.setText("SR")

        for key in self.labels:
            self.labels[key].setText(texts[key])

        self.table.setHorizontalHeaderLabels(headers)

    # ➕ DODAJ
    def add_data(self):
        values = []

        for key in self.inputs:
            widget = self.inputs[key]
            if isinstance(widget, QComboBox):
                values.append(widget.currentText())
            else:
                values.append(widget.text())

        values.append(datetime.now().strftime("%Y-%m-%d %H:%M"))

        self.conn.execute("""
        INSERT INTO proizvodi 
        (kategorija, proizvodjac, sifra, opis, dobavljac, komentar, masina, jedinica, kolicina, minimum, maksimum, datum)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, values)

        self.conn.commit()
        self.load_data()

    # ❌ DELETE
    def delete_data(self):
        row = self.table.currentRow()
        if row >= 0:
            id_val = self.table.item(row, 0).text()
            self.conn.execute("DELETE FROM proizvodi WHERE id=?", (id_val,))
            self.conn.commit()
            self.load_data()

    # 📊 LOAD
    def load_data(self):
        self.table.setRowCount(0)

        for row_number, row_data in enumerate(self.conn.execute("SELECT * FROM proizvodi")):
            self.table.insertRow(row_number)
            for col, data in enumerate(row_data):
                self.table.setItem(row_number, col, QTableWidgetItem(str(data)))

    # 🔍 SEARCH
    def search_data(self):
        text = self.inputs["sifra"].text()

        query = "SELECT * FROM proizvodi WHERE sifra LIKE ?"
        results = self.conn.execute(query, ('%' + text + '%',))

        self.table.setRowCount(0)
        for row_number, row_data in enumerate(results):
            self.table.insertRow(row_number)
            for col, data in enumerate(row_data):
                self.table.setItem(row_number, col, QTableWidgetItem(str(data)))

    # 🧹 CLEAR
    def clear_fields(self):
        for key in self.inputs:
            widget = self.inputs[key]
            if isinstance(widget, QComboBox):
                widget.setCurrentIndex(0)
            else:
                widget.clear()

    # 📌 LOAD SELECTED ROW
    def load_selected_row(self, row, column):
        for i, key in enumerate(self.inputs):
            widget = self.inputs[key]
            value = self.table.item(row, i+1).text()

            if isinstance(widget, QComboBox):
                index = widget.findText(value)
                if index >= 0:
                    widget.setCurrentIndex(index)
            else:
                widget.setText(value)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MagacinApp()
    win.show()
    sys.exit(app.exec_())