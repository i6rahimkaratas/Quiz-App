import sys
import json
import random
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QLineEdit, 
                             QRadioButton, QButtonGroup, QMessageBox, QListWidget,
                             QTabWidget, QTextEdit, QGroupBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class VocabQuizApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.words = []  # [{word: "", definition: "", correct: 0, wrong: 0}]
        self.current_quiz = []
        self.current_question = 0
        self.wrong_answers = []
        self.quiz_active = False
        
        self.init_ui()
        self.load_words()
        
    def init_ui(self):
        self.setWindowTitle('Kelime Quiz Uygulaması')
        self.setGeometry(100, 100, 800, 600)
        
        # Ana widget ve tab widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # Tab 1: Kelime Ekleme
        self.add_word_tab = QWidget()
        self.setup_add_word_tab()
        self.tabs.addTab(self.add_word_tab, "Kelime Ekle")
        
        # Tab 2: Quiz
        self.quiz_tab = QWidget()
        self.setup_quiz_tab()
        self.tabs.addTab(self.quiz_tab, "Quiz")
        
        # Tab 3: Kelime Listesi
        self.word_list_tab = QWidget()
        self.setup_word_list_tab()
        self.tabs.addTab(self.word_list_tab, "Kelime Listesi")
        
    def setup_add_word_tab(self):
        layout = QVBoxLayout(self.add_word_tab)
        layout.setSpacing(15)
        
        title = QLabel("Yeni Kelime Ekle")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Kelime girişi
        word_group = QGroupBox("Kelime")
        word_layout = QVBoxLayout()
        self.word_input = QLineEdit()
        self.word_input.setPlaceholderText("Örn: Hello")
        self.word_input.setFont(QFont("Arial", 12))
        word_layout.addWidget(self.word_input)
        word_group.setLayout(word_layout)
        layout.addWidget(word_group)
        
        # Tanım girişi
        def_group = QGroupBox("Tanım")
        def_layout = QVBoxLayout()
        self.definition_input = QTextEdit()
        self.definition_input.setPlaceholderText("Örn: Merhaba")
        self.definition_input.setFont(QFont("Arial", 12))
        self.definition_input.setMaximumHeight(100)
        def_layout.addWidget(self.definition_input)
        def_group.setLayout(def_layout)
        layout.addWidget(def_group)
        
        # Ekle butonu
        add_btn = QPushButton("Kelime Ekle")
        add_btn.setFont(QFont("Arial", 12))
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        add_btn.clicked.connect(self.add_word)
        layout.addWidget(add_btn)
        
        layout.addStretch()
        
    def setup_quiz_tab(self):
        layout = QVBoxLayout(self.quiz_tab)
        layout.setSpacing(20)
        
        # Başlat butonu
        self.start_btn = QPushButton("Quiz'i Başlat")
        self.start_btn.setFont(QFont("Arial", 14, QFont.Bold))
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                padding: 15px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
        """)
        self.start_btn.clicked.connect(self.start_quiz)
        layout.addWidget(self.start_btn)
        
        # Soru alanı
        self.question_label = QLabel()
        self.question_label.setFont(QFont("Arial", 14, QFont.Bold))
        self.question_label.setWordWrap(True)
        self.question_label.setAlignment(Qt.AlignCenter)
        self.question_label.setStyleSheet("padding: 20px; background-color: #f0f0f0; border-radius: 5px;")
        self.question_label.hide()
        layout.addWidget(self.question_label)
        
        # Şıklar
        options_widget = QWidget()
        options_layout = QVBoxLayout(options_widget)
        self.option_group = QButtonGroup()
        self.options = []
        
        for i in range(4):
            radio = QRadioButton()
            radio.setFont(QFont("Arial", 12))
            radio.setStyleSheet("padding: 10px;")
            self.options.append(radio)
            self.option_group.addButton(radio, i)
            options_layout.addWidget(radio)
        
        options_widget.hide()
        self.options_widget = options_widget
        layout.addWidget(options_widget)
        
        # Cevapla butonu
        self.answer_btn = QPushButton("Cevapla")
        self.answer_btn.setFont(QFont("Arial", 12))
        self.answer_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #e68900;
            }
        """)
        self.answer_btn.clicked.connect(self.check_answer)
        self.answer_btn.hide()
        layout.addWidget(self.answer_btn)
        
        layout.addStretch()
        
    def setup_word_list_tab(self):
        layout = QVBoxLayout(self.word_list_tab)
        
        title = QLabel("Kayıtlı Kelimeler")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        self.word_list = QListWidget()
        self.word_list.setFont(QFont("Arial", 11))
        layout.addWidget(self.word_list)
        
        # Sil butonu
        delete_btn = QPushButton("Seçili Kelimeyi Sil")
        delete_btn.setFont(QFont("Arial", 11))
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        delete_btn.clicked.connect(self.delete_word)
        layout.addWidget(delete_btn)
        
    def add_word(self):
        word = self.word_input.text().strip()
        definition = self.definition_input.toPlainText().strip()
        
        if not word or not definition:
            QMessageBox.warning(self, "Uyarı", "Lütfen hem kelime hem de tanım girin!")
            return
        
        # Kelime zaten var mı kontrol et
        for w in self.words:
            if w['word'].lower() == word.lower():
                QMessageBox.warning(self, "Uyarı", "Bu kelime zaten kayıtlı!")
                return
        
        self.words.append({
            'word': word,
            'definition': definition,
            'correct': 0,
            'wrong': 0
        })
        
        self.save_words()
        self.update_word_list()
        
        self.word_input.clear()
        self.definition_input.clear()
        
        QMessageBox.information(self, "Başarılı", f"'{word}' kelimesi eklendi!")
        
    def delete_word(self):
        current_row = self.word_list.currentRow()
        if current_row >= 0:
            word = self.words[current_row]['word']
            reply = QMessageBox.question(self, 'Silme Onayı', 
                                        f"'{word}' kelimesini silmek istediğinize emin misiniz?",
                                        QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                del self.words[current_row]
                self.save_words()
                self.update_word_list()
        
    def start_quiz(self):
        if len(self.words) < 4:
            QMessageBox.warning(self, "Uyarı", "En az 4 kelime ekleyin!")
            return
        
        self.quiz_active = True
        self.current_question = 0
        self.wrong_answers = []
        
        # Quiz listesini hazırla
        self.current_quiz = self.words.copy()
        random.shuffle(self.current_quiz)
        
        self.start_btn.hide()
        self.question_label.show()
        self.options_widget.show()
        self.answer_btn.show()
        
        self.show_question()
        
    def show_question(self):
        if self.current_question >= len(self.current_quiz):
            self.end_quiz()
            return
        
        current_word = self.current_quiz[self.current_question]
        self.question_label.setText(f"Soru {self.current_question + 1}/{len(self.current_quiz)}\n\n{current_word['word']}")
        
        # Şıkları hazırla
        correct_answer = current_word['definition']
        other_words = [w for w in self.words if w['word'] != current_word['word']]
        wrong_options = random.sample(other_words, min(3, len(other_words)))
        
        all_options = [correct_answer] + [w['definition'] for w in wrong_options]
        random.shuffle(all_options)
        
        self.correct_index = all_options.index(correct_answer)
        
        for i, option in enumerate(self.options):
            option.setText(all_options[i])
            option.setChecked(False)
            
    def check_answer(self):
        selected = self.option_group.checkedId()
        
        if selected == -1:
            QMessageBox.warning(self, "Uyarı", "Lütfen bir şık seçin!")
            return
        
        current_word = self.current_quiz[self.current_question]
        
        if selected == self.correct_index:
            QMessageBox.information(self, "Doğru!", "Tebrikler, doğru cevap!")
            current_word['correct'] += 1
        else:
            QMessageBox.warning(self, "Yanlış!", f"Doğru cevap: {current_word['definition']}")
            current_word['wrong'] += 1
            self.wrong_answers.append(current_word)
        
        self.current_question += 1
        self.show_question()
        
    def end_quiz(self):
        self.quiz_active = False
        self.save_words()
        
        if self.wrong_answers:
            reply = QMessageBox.question(self, "Quiz Bitti!", 
                                        f"Quiz tamamlandı!\n\n"
                                        f"Yanlış cevaplanan {len(self.wrong_answers)} kelime var.\n"
                                        f"Bu kelimeleri tekrar çözmek ister misiniz?",
                                        QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                self.current_quiz = self.wrong_answers.copy()
                random.shuffle(self.current_quiz)
                self.current_question = 0
                self.wrong_answers = []
                self.quiz_active = True
                self.show_question()
                return
        else:
            QMessageBox.information(self, "Tebrikler!", "Tüm soruları doğru cevapladınız!")
        
        self.question_label.hide()
        self.options_widget.hide()
        self.answer_btn.hide()
        self.start_btn.show()
        
    def update_word_list(self):
        self.word_list.clear()
        for word in self.words:
            self.word_list.addItem(f"{word['word']} - {word['definition']} "
                                  f"(✓{word['correct']} ✗{word['wrong']})")
    
    def save_words(self):
        try:
            with open('vocabulary.json', 'w', encoding='utf-8') as f:
                json.dump(self.words, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Kayıt hatası: {e}")
    
    def load_words(self):
        try:
            with open('vocabulary.json', 'r', encoding='utf-8') as f:
                self.words = json.load(f)
                self.update_word_list()
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f"Yükleme hatası: {e}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = VocabQuizApp()
    window.show()
    sys.exit(app.exec_())