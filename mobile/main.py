"""
Simple Mobile Banking App - KivyMD UI implementation
"""
import os
import sys
import threading
import time
from datetime import datetime

# Set window size for mobile phone simulation
from kivy.config import Config
Config.set('graphics', 'width', '380')
Config.set('graphics', 'height', '720')
Config.set('graphics', 'resizable', '0')

from kivy.clock import Clock
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.core.clipboard import Clipboard

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.button import MDFlatButton, MDRaisedButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.snackbar import Snackbar

def show_toast(text: str):
    try:
        sb = Snackbar()
        sb.text = text
        sb.duration = 2
        sb.open()
    except Exception:
        print(f"[TOAST] {text}")
from kivymd.uix.card import MDCard
from kivymd.uix.list import OneLineListItem, TwoLineAvatarIconListItem, IconLeftWidget, IconRightWidget

from mobile.services.api_service import api_service

KV = '''
#:import SlideTransition kivy.uix.screenmanager.SlideTransition

ScreenManager:
    SplashScreen:
        name: 'splash'
    LoginScreen:
        name: 'login'
    RegisterScreen:
        name: 'register'
    MainScreen:
        name: 'main'

<SplashScreen>:
    MDFloatLayout:
        md_bg_color: 0.1, 0.4, 0.8, 1
        
        MDCard:
            size_hint: None, None
            size: "120dp", "120dp"
            pos_hint: {"center_x": .5, "center_y": .6}
            radius: [60,]
            md_bg_color: 1, 1, 1, 0.2
            elevation: 0
            
            MDIcon:
                icon: "bank"
                font_size: "64sp"
                pos_hint: {"center_x": .5, "center_y": .5}
                theme_text_color: "Custom"
                text_color: 1, 1, 1, 1

        MDLabel:
            text: "Simple Bank"
            font_style: "H4"
            bold: True
            halign: "center"
            theme_text_color: "Custom"
            text_color: 1, 1, 1, 1
            pos_hint: {"center_y": .42}

        MDLabel:
            text: "Your Money. Simple."
            font_style: "Subtitle1"
            halign: "center"
            theme_text_color: "Custom"
            text_color: 0.9, 0.95, 1, 1
            pos_hint: {"center_y": .36}

<LoginScreen>:
    MDFloatLayout:
        md_bg_color: 0.97, 0.98, 1, 1

        MDCard:
            size_hint: 0.9, 0.88
            pos_hint: {"center_x": .5, "center_y": .5}
            radius: [20,]
            padding: "24dp"
            spacing: "16dp"
            elevation: 4
            md_bg_color: 1, 1, 1, 1

            MDBoxLayout:
                orientation: 'vertical'
                spacing: "12dp"

                MDIcon:
                    icon: "bank-transfer"
                    font_size: "48sp"
                    halign: "center"
                    theme_text_color: "Primary"
                    size_hint_y: None
                    height: "50dp"

                MDLabel:
                    text: "Welcome Back"
                    font_style: "H5"
                    bold: True
                    halign: "center"
                    size_hint_y: None
                    height: "32dp"

                MDLabel:
                    text: "Log in to manage your account"
                    font_style: "Caption"
                    halign: "center"
                    theme_text_color: "Secondary"
                    size_hint_y: None
                    height: "20dp"

                Widget:
                    size_hint_y: None
                    height: "10dp"

                MDTextField:
                    id: email_input
                    hint_text: "Email Address"
                    icon_right: "email"
                    mode: "rectangle"
                    text: "rahul@demo.com"

                MDTextField:
                    id: password_input
                    hint_text: "Password"
                    password: True
                    icon_right: "key"
                    mode: "rectangle"
                    text: "password123"

                MDBoxLayout:
                    size_hint_y: None
                    height: "30dp"
                    spacing: "10dp"

                    Widget:

                    MDFlatButton:
                        text: "Demo Accounts Quick Fill"
                        theme_text_color: "Custom"
                        text_color: 0.1, 0.4, 0.8, 1
                        on_release: root.show_demo_selector()

                MDRaisedButton:
                    text: "LOG IN"
                    font_size: "16sp"
                    bold: True
                    size_hint_x: 1
                    size_hint_y: None
                    height: "48dp"
                    md_bg_color: 0.1, 0.4, 0.8, 1
                    on_release: root.do_login()

                MDFlatButton:
                    text: "Don't have an account? Create New Account"
                    size_hint_x: 1
                    theme_text_color: "Custom"
                    text_color: 0.1, 0.4, 0.8, 1
                    on_release: root.go_to_register()

<RegisterScreen>:
    MDFloatLayout:
        md_bg_color: 0.97, 0.98, 1, 1

        MDCard:
            size_hint: 0.9, 0.92
            pos_hint: {"center_x": .5, "center_y": .5}
            radius: [20,]
            padding: "20dp"
            spacing: "10dp"
            elevation: 4
            md_bg_color: 1, 1, 1, 1

            MDBoxLayout:
                orientation: 'vertical'
                spacing: "8dp"

                MDLabel:
                    text: "Create Account"
                    font_style: "H5"
                    bold: True
                    halign: "center"
                    size_hint_y: None
                    height: "30dp"

                MDLabel:
                    text: "Join Simple Banking in seconds"
                    font_style: "Caption"
                    halign: "center"
                    theme_text_color: "Secondary"
                    size_hint_y: None
                    height: "18dp"

                MDTextField:
                    id: name_input
                    hint_text: "Full Name"
                    icon_right: "account"
                    mode: "rectangle"

                MDTextField:
                    id: reg_email_input
                    hint_text: "Email Address"
                    icon_right: "email"
                    mode: "rectangle"

                MDTextField:
                    id: phone_input
                    hint_text: "Phone Number"
                    icon_right: "phone"
                    mode: "rectangle"

                MDTextField:
                    id: reg_password_input
                    hint_text: "Password (min 6 chars)"
                    password: True
                    icon_right: "lock"
                    mode: "rectangle"

                MDTextField:
                    id: confirm_password_input
                    hint_text: "Confirm Password"
                    password: True
                    icon_right: "lock-check"
                    mode: "rectangle"

                MDBoxLayout:
                    size_hint_y: None
                    height: "44dp"
                    spacing: "4dp"

                    MDTextField:
                        id: upi_suffix_input
                        hint_text: "Custom UPI (e.g. rahul → rahul@simplebank)"
                        icon_right: "bank-transfer"
                        mode: "rectangle"

                MDLabel:
                    text: "Leave UPI blank to auto-generate from email"
                    font_style: "Caption"
                    theme_text_color: "Secondary"
                    halign: "center"
                    size_hint_y: None
                    height: "16dp"

                MDRaisedButton:
                    text: "REGISTER"
                    font_size: "16sp"
                    bold: True
                    size_hint_x: 1
                    size_hint_y: None
                    height: "48dp"
                    md_bg_color: 0.1, 0.4, 0.8, 1
                    on_release: root.do_register()

                MDFlatButton:
                    text: "Already have an account? Log In"
                    size_hint_x: 1
                    theme_text_color: "Custom"
                    text_color: 0.1, 0.4, 0.8, 1
                    on_release: root.go_to_login()

<MainScreen>:
    MDFloatLayout:
        MDBottomNavigation:
            id: bottom_nav
            selected_color_level: "700"

            MDBottomNavigationItem:
                name: 'home_tab'
                text: 'Home'
                icon: 'home'

                MDBoxLayout:
                    orientation: 'vertical'
                    padding: "16dp"
                    spacing: "14dp"

                    # Header Greeting
                    MDBoxLayout:
                        size_hint_y: None
                        height: "50dp"
                        
                        MDBoxLayout:
                            orientation: 'vertical'
                            MDLabel:
                                id: user_greeting
                                text: "Hello, User 👋"
                                font_style: "H6"
                                bold: True
                            MDLabel:
                                text: "Welcome to Simple Banking"
                                font_style: "Caption"
                                theme_text_color: "Secondary"
                        
                        MDIconButton:
                            icon: "refresh"
                            on_release: root.refresh_home_data()

                    # Balance Card
                    MDCard:
                        size_hint_y: None
                        height: "130dp"
                        radius: [16,]
                        padding: "16dp"
                        md_bg_color: 0.1, 0.4, 0.8, 1
                        elevation: 4

                        MDFloatLayout:
                            MDLabel:
                                text: "Account Balance"
                                font_style: "Subtitle2"
                                theme_text_color: "Custom"
                                text_color: 0.85, 0.9, 1, 1
                                pos_hint: {"x": 0, "top": 1}

                            MDLabel:
                                id: balance_label
                                text: "₹0.00"
                                font_style: "H4"
                                bold: True
                                theme_text_color: "Custom"
                                text_color: 1, 1, 1, 1
                                pos_hint: {"x": 0, "center_y": .45}

                            MDIconButton:
                                id: toggle_balance_btn
                                icon: "eye"
                                theme_text_color: "Custom"
                                text_color: 1, 1, 1, 1
                                pos_hint: {"right": 1, "top": 1}
                                on_release: root.toggle_balance_visibility()

                            MDLabel:
                                id: account_num_label
                                text: "Acc: 1000123456"
                                font_style: "Caption"
                                theme_text_color: "Custom"
                                text_color: 0.85, 0.9, 1, 1
                                pos_hint: {"x": 0, "y": 0}

                    # Quick Actions Grid
                    MDLabel:
                        text: "Quick Actions"
                        font_style: "Subtitle1"
                        bold: True
                        size_hint_y: None
                        height: "24dp"

                    MDGridLayout:
                        cols: 4
                        spacing: "12dp"
                        size_hint_y: None
                        height: "80dp"

                        # Send Button
                        MDCard:
                            orientation: 'vertical'
                            padding: "8dp"
                            radius: [12,]
                            ripple_behavior: True
                            on_release: root.switch_tab('send_tab')
                            MDIcon:
                                icon: "send-circle"
                                font_size: "32sp"
                                halign: "center"
                                theme_text_color: "Custom"
                                text_color: 0.1, 0.4, 0.8, 1
                            MDLabel:
                                text: "Send"
                                font_style: "Caption"
                                halign: "center"

                        # Receive Button
                        MDCard:
                            orientation: 'vertical'
                            padding: "8dp"
                            radius: [12,]
                            ripple_behavior: True
                            on_release: root.switch_tab('receive_tab')
                            MDIcon:
                                icon: "qrcode"
                                font_size: "32sp"
                                halign: "center"
                                theme_text_color: "Custom"
                                text_color: 0.1, 0.6, 0.3, 1
                            MDLabel:
                                text: "Receive"
                                font_style: "Caption"
                                halign: "center"

                        # Deposit Button
                        MDCard:
                            orientation: 'vertical'
                            padding: "8dp"
                            radius: [12,]
                            ripple_behavior: True
                            on_release: root.show_deposit_dialog()
                            MDIcon:
                                icon: "plus-circle"
                                font_size: "32sp"
                                halign: "center"
                                theme_text_color: "Custom"
                                text_color: 0.8, 0.5, 0.1, 1
                            MDLabel:
                                text: "Deposit"
                                font_style: "Caption"
                                halign: "center"

                        # Withdraw Button
                        MDCard:
                            orientation: 'vertical'
                            padding: "8dp"
                            radius: [12,]
                            ripple_behavior: True
                            on_release: root.show_withdraw_dialog()
                            MDIcon:
                                icon: "minus-circle"
                                font_size: "32sp"
                                halign: "center"
                                theme_text_color: "Custom"
                                text_color: 0.8, 0.2, 0.2, 1
                            MDLabel:
                                text: "Withdraw"
                                font_style: "Caption"
                                halign: "center"

                    # Recent Transactions Header
                    MDBoxLayout:
                        size_hint_y: None
                        height: "30dp"
                        MDLabel:
                            text: "Recent Transactions"
                            font_style: "Subtitle1"
                            bold: True
                        MDFlatButton:
                            text: "View All"
                            theme_text_color: "Custom"
                            text_color: 0.1, 0.4, 0.8, 1
                            on_release: root.switch_tab('txs_tab')

                    # Recent Transactions List
                    ScrollView:
                        MDList:
                            id: recent_tx_list

            MDBottomNavigationItem:
                name: 'send_tab'
                text: 'Send'
                icon: 'cash-fast'

                MDBoxLayout:
                    orientation: 'vertical'
                    padding: "20dp"
                    spacing: "14dp"

                    MDLabel:
                        text: "Send / Pay Money"
                        font_style: "H5"
                        bold: True
                        size_hint_y: None
                        height: "36dp"

                    MDLabel:
                        text: "Pay via UPI ID, Account No, Phone or Email"
                        font_style: "Caption"
                        theme_text_color: "Secondary"
                        size_hint_y: None
                        height: "20dp"

                    MDBoxLayout:
                        size_hint_y: None
                        height: "52dp"
                        spacing: "6dp"

                        MDTextField:
                            id: send_receiver_input
                            hint_text: "UPI ID / Phone / Email / Acc No."
                            icon_right: "bank-transfer"
                            mode: "rectangle"

                        MDRaisedButton:
                            text: "CHECK"
                            size_hint_x: None
                            width: "72dp"
                            height: "48dp"
                            md_bg_color: 0.1, 0.5, 0.3, 1
                            on_release: root.validate_upi_live()

                    MDLabel:
                        id: upi_lookup_label
                        text: ""
                        font_style: "Caption"
                        theme_text_color: "Secondary"
                        size_hint_y: None
                        height: "18dp"

                    MDTextField:
                        id: send_amount_input
                        hint_text: "Amount (₹)"
                        input_filter: "float"
                        icon_right: "currency-inr"
                        mode: "rectangle"

                    MDTextField:
                        id: send_note_input
                        hint_text: "Note (e.g. Rent, Split bill)"
                        icon_right: "note-text"
                        mode: "rectangle"

                    MDBoxLayout:
                        size_hint_y: None
                        height: "52dp"
                        spacing: "8dp"

                        MDRaisedButton:
                            text: "UPI PAY"
                            font_size: "14sp"
                            bold: True
                            size_hint_x: 0.5
                            height: "48dp"
                            md_bg_color: 0.55, 0.0, 0.55, 1
                            on_release: root.confirm_upi_pay()

                        MDRaisedButton:
                            text: "SEND"
                            font_size: "14sp"
                            bold: True
                            size_hint_x: 0.5
                            height: "48dp"
                            md_bg_color: 0.1, 0.4, 0.8, 1
                            on_release: root.confirm_send_money()

                    Widget:

            MDBottomNavigationItem:
                name: 'receive_tab'
                text: 'Receive'
                icon: 'qrcode-scan'

                MDBoxLayout:
                    orientation: 'vertical'
                    padding: "16dp"
                    spacing: "12dp"

                    MDLabel:
                        text: "Receive Money (Your Payment QR)"
                        font_style: "H5"
                        bold: True
                        size_hint_y: None
                        height: "36dp"

                    MDCard:
                        size_hint: 0.95, None
                        height: "360dp"
                        pos_hint: {"center_x": .5}
                        padding: "16dp"
                        radius: [16,]
                        elevation: 3

                        MDBoxLayout:
                            orientation: 'vertical'
                            spacing: "8dp"

                            Image:
                                id: receive_qr_img
                                source: ""
                                size_hint_y: None
                                height: "140dp"

                            MDLabel:
                                id: receive_demo_upi
                                text: "UPI ID: user@simplebank"
                                font_style: "Subtitle1"
                                bold: True
                                halign: "center"

                            MDLabel:
                                id: receive_acc_no
                                text: "Account No: 1000123456"
                                font_style: "Body2"
                                theme_text_color: "Secondary"
                                halign: "center"

                            MDLabel:
                                id: receive_ifsc
                                text: "IFSC Code: SIMP0001001"
                                font_style: "Body2"
                                theme_text_color: "Secondary"
                                halign: "center"

                            MDBoxLayout:
                                spacing: "10dp"
                                size_hint_y: None
                                height: "40dp"
                                pos_hint: {"center_x": .5}

                                MDRaisedButton:
                                    text: "COPY UPI ID"
                                    on_release: root.copy_bank_id()

                                MDRaisedButton:
                                    text: "COPY ACC DETAILS"
                                    md_bg_color: 0.2, 0.6, 0.3, 1
                                    on_release: root.copy_acc_details()

                    Widget:

            MDBottomNavigationItem:
                name: 'txs_tab'
                text: 'Transactions'
                icon: 'history'

                MDBoxLayout:
                    orientation: 'vertical'
                    padding: "14dp"
                    spacing: "10dp"

                    MDLabel:
                        text: "Your Transactions"
                        font_style: "H5"
                        bold: True
                        size_hint_y: None
                        height: "36dp"

                    # Search & Filter controls
                    MDBoxLayout:
                        size_hint_y: None
                        height: "48dp"
                        spacing: "8dp"

                        MDTextField:
                            id: tx_search_input
                            hint_text: "Search transactions..."
                            icon_right: "magnify"
                            mode: "rectangle"
                            on_text_validate: root.load_all_transactions()

                        MDRaisedButton:
                            text: "SEARCH"
                            height: "48dp"
                            on_release: root.load_all_transactions()

                    ScrollView:
                        MDList:
                            id: all_tx_list

            MDBottomNavigationItem:
                name: 'profile_tab'
                text: 'Profile'
                icon: 'account'

                MDBoxLayout:
                    orientation: 'vertical'
                    padding: "20dp"
                    spacing: "14dp"

                    MDCard:
                        size_hint_y: None
                        height: "160dp"
                        padding: "16dp"
                        radius: [16,]
                        elevation: 2

                        MDBoxLayout:
                            spacing: "16dp"

                            MDIcon:
                                icon: "account-circle"
                                font_size: "64sp"
                                theme_text_color: "Custom"
                                text_color: 0.1, 0.4, 0.8, 1
                                size_hint_x: None
                                width: "64dp"

                            MDBoxLayout:
                                orientation: 'vertical'
                                MDLabel:
                                    id: profile_name
                                    text: "User Name"
                                    font_style: "H6"
                                    bold: True
                                MDLabel:
                                    id: profile_email
                                    text: "email@domain.com"
                                    font_style: "Caption"
                                    theme_text_color: "Secondary"
                                MDLabel:
                                    id: profile_phone
                                    text: "+91 9876543210"
                                    font_style: "Caption"
                                    theme_text_color: "Secondary"
                                MDLabel:
                                    id: profile_upi_id
                                    text: "UPI: user@simplebank"
                                    font_style: "Caption"
                                    theme_text_color: "Custom"
                                    text_color: 0.55, 0.0, 0.55, 1
                                    bold: True
                                MDLabel:
                                    id: profile_bank_details
                                    text: "Acc: 1000123456 | IFSC: SIMP0001001"
                                    font_style: "Caption"
                                    theme_text_color: "Primary"
                                    bold: True

                    MDCard:
                        orientation: 'vertical'
                        size_hint_y: None
                        height: "180dp"
                        padding: "10dp"
                        radius: [16,]
                        elevation: 2

                        OneLineListItem:
                            text: "Account Security & Password"
                            on_release: root.show_change_password_dialog()

                        OneLineListItem:
                            text: "Simulated Banking Info & Rules"
                            on_release: root.show_info_dialog()

                        OneLineListItem:
                            text: "Log Out"
                            theme_text_color: "Custom"
                            text_color: 0.8, 0.2, 0.2, 1
                            on_release: root.do_logout()

                    Widget:
'''

class SplashScreen(MDScreen):
    def on_enter(self):
        Clock.schedule_once(self.switch_to_login, 2.0)

    def switch_to_login(self, dt):
        self.manager.transition = SlideTransition(direction='left')
        self.manager.current = 'login'

class LoginScreen(MDScreen):
    dialog = None

    def do_login(self):
        email = self.ids.email_input.text.strip()
        password = self.ids.password_input.text.strip()

        if not email:
            self.show_snackbar("Please enter your email.")
            return
        if not password:
            self.show_snackbar("Please enter your password.")
            return

        success, msg, data = api_service.login(email, password)
        if success:
            self.show_snackbar("Login successful!")
            main_screen = self.manager.get_screen('main')
            main_screen.init_dashboard()
            self.manager.transition = SlideTransition(direction='left')
            self.manager.current = 'main'
        else:
            self.show_snackbar(msg)

    def show_demo_selector(self):
        if not self.dialog:
            content = Builder.load_string('''
MDBoxLayout:
    orientation: 'vertical'
    size_hint_y: None
    height: "150dp"
    spacing: "8dp"

    MDRaisedButton:
        text: "Rahul Sharma (rahul@demo.com)"
        size_hint_x: 1
        on_release: app.root.get_screen('login').set_demo("rahul@demo.com")

    MDRaisedButton:
        text: "Priya Patel (priya@demo.com)"
        size_hint_x: 1
        on_release: app.root.get_screen('login').set_demo("priya@demo.com")

    MDRaisedButton:
        text: "Arjun Kumar (arjun@demo.com)"
        size_hint_x: 1
        on_release: app.root.get_screen('login').set_demo("arjun@demo.com")
''')
            self.dialog = MDDialog(
                title="Select Demo Account",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(text="CANCEL", on_release=lambda x: self.dialog.dismiss())
                ]
            )
        self.dialog.open()

    def set_demo(self, email):
        self.ids.email_input.text = email
        self.ids.password_input.text = "password123"
        if self.dialog:
            self.dialog.dismiss()

    def go_to_register(self):
        self.manager.transition = SlideTransition(direction='left')
        self.manager.current = 'register'

    def show_snackbar(self, text):
        show_toast(text)

class RegisterScreen(MDScreen):
    def do_register(self):
        name = self.ids.name_input.text.strip()
        email = self.ids.reg_email_input.text.strip()
        phone = self.ids.phone_input.text.strip()
        pwd = self.ids.reg_password_input.text.strip()
        confirm_pwd = self.ids.confirm_password_input.text.strip()

        if not name or not email or not phone or not pwd:
            self.show_snackbar("Please fill in all fields.")
            return

        if pwd != confirm_pwd:
            self.show_snackbar("Passwords do not match.")
            return

        if len(pwd) < 6:
            self.show_snackbar("Password must be at least 6 characters.")
            return

        custom_upi = self.ids.upi_suffix_input.text.strip().lower() if hasattr(self.ids, 'upi_suffix_input') else ""
        success, msg, data = api_service.register(name, email, phone, pwd, custom_upi_suffix=custom_upi)
        if success:
            upi_assigned = data.get('upi_id', f"{email.split('@')[0]}@simplebank") if data else ''
            self.show_snackbar(f"Account created! Your UPI: {upi_assigned}")
            self.go_to_login()
        else:
            self.show_snackbar(msg)

    def go_to_login(self):
        self.manager.transition = SlideTransition(direction='right')
        self.manager.current = 'login'

    def show_snackbar(self, text):
        show_toast(text)

class MainScreen(MDScreen):
    balance_hidden = False
    current_balance = 0.0
    dialog = None

    def init_dashboard(self):
        user = api_service.user
        if not user:
            return

        self.ids.user_greeting.text = f"Hello, {user['full_name']} 👋"
        self.current_balance = user['balance']
        self.ids.account_num_label.text = f"Acc: {user.get('account_number', '')}"
        self.update_balance_display()

        # Update receive tab bank details
        upi_id = user.get('upi_id', f"{user['email'].split('@')[0]}@simplebank")
        acc_num = user.get('account_number', '')
        ifsc = user.get('ifsc_code', 'SIMP0001001')

        self.ids.receive_demo_upi.text = f"UPI ID: {upi_id}"
        self.ids.receive_acc_no.text = f"Account No: {acc_num}"
        self.ids.receive_ifsc.text = f"IFSC Code: {ifsc}"

        # Update profile tab details
        self.ids.profile_name.text = user['full_name']
        self.ids.profile_email.text = user['email']
        self.ids.profile_phone.text = user['phone']
        self.ids.profile_upi_id.text = f"UPI: {upi_id}"
        self.ids.profile_bank_details.text = f"Acc: {acc_num} | IFSC: {ifsc}"

        # Fetch UPI QR code PNG image from backend
        success, qr_path = api_service.download_qr()
        if success and qr_path:
            self.ids.receive_qr_img.source = qr_path
            self.ids.receive_qr_img.reload()

        self.refresh_home_data()

    def refresh_home_data(self):
        # Refresh balance
        success, bdata = api_service.get_balance()
        if success:
            self.current_balance = bdata['balance']
            self.update_balance_display()

        # Load recent transactions
        success, txs = api_service.get_transactions()
        if success:
            self.populate_transaction_list(self.ids.recent_tx_list, txs[:5])
            self.populate_transaction_list(self.ids.all_tx_list, txs)

    def load_all_transactions(self):
        query = self.ids.tx_search_input.text.strip()
        success, txs = api_service.get_transactions(query=query)
        if success:
            self.populate_transaction_list(self.ids.all_tx_list, txs)

    def populate_transaction_list(self, list_widget, transactions):
        list_widget.clear_widgets()
        user_id = api_service.user['id'] if api_service.user else None

        if not transactions:
            item = OneLineListItem(text="No transactions found.")
            list_widget.add_widget(item)
            return

        for tx in transactions:
            is_credit = False
            title = tx['description'] or "Banking Transaction"

            if tx['transaction_type'] == "DEPOSIT":
                is_credit = True
                subtitle = f"Demo Deposit • {tx['transaction_id']}"
            elif tx['transaction_type'] == "WITHDRAW":
                is_credit = False
                subtitle = f"Demo Cash Withdrawal • {tx['transaction_id']}"
            elif tx['receiver_id'] == user_id:
                is_credit = True
                sender = tx.get('sender_name') or "User"
                subtitle = f"Received from {sender} • {tx['transaction_id']}"
            else:
                is_credit = False
                receiver = tx.get('receiver_name') or "User"
                subtitle = f"Sent to {receiver} • {tx['transaction_id']}"

            sign = "+" if is_credit else "-"
            amount_str = f"{sign}₹{tx['amount']:,.2f}"
            
            icon_name = "arrow-down-left" if is_credit else "arrow-up-right"
            icon_color = (0.1, 0.6, 0.3, 1) if is_credit else (0.8, 0.2, 0.2, 1)

            item = TwoLineAvatarIconListItem(
                text=f"{title} ({amount_str})",
                secondary_text=subtitle,
                on_release=lambda x, t=tx: self.show_tx_detail(t)
            )
            
            left_icon = IconLeftWidget(icon=icon_name, theme_text_color="Custom", text_color=icon_color)
            item.add_widget(left_icon)
            list_widget.add_widget(item)

    def toggle_balance_visibility(self):
        self.balance_hidden = not self.balance_hidden
        self.update_balance_display()

    def update_balance_display(self):
        if self.balance_hidden:
            self.ids.balance_label.text = "₹ • • • • • •"
            self.ids.toggle_balance_btn.icon = "eye-off"
        else:
            self.ids.balance_label.text = f"₹{self.current_balance:,.2f}"
            self.ids.toggle_balance_btn.icon = "eye"

    def switch_tab(self, tab_name):
        self.ids.bottom_nav.switch_tab(tab_name)

    def validate_upi_live(self):
        """Live UPI ID lookup — shows the registered name or error."""
        upi_input = self.ids.send_receiver_input.text.strip().lower()
        label = self.ids.upi_lookup_label
        if not upi_input:
            label.text = ""
            return
        if '@' not in upi_input:
            label.text = "ℹ️ Not a UPI ID. Will try email/phone/account number."
            label.theme_text_color = "Secondary"
            return

        def do_check():
            ok, result = api_service.validate_upi_id(upi_input)
            def update(dt):
                if ok and result and result.get('registered'):
                    label.text = f"✅ {result['name']} ({result['upi_id']})"
                    label.theme_text_color = "Custom"
                    label.text_color = (0.1, 0.6, 0.2, 1)
                elif ok and result and not result.get('registered'):
                    label.text = "⚠️ UPI ID valid format but not in SimpleBank."
                    label.theme_text_color = "Custom"
                    label.text_color = (0.8, 0.5, 0.0, 1)
                else:
                    label.text = "❌ Invalid UPI ID format."
                    label.theme_text_color = "Custom"
                    label.text_color = (0.8, 0.1, 0.1, 1)
            Clock.schedule_once(update, 0)

        threading.Thread(target=do_check, daemon=True).start()

    def confirm_upi_pay(self):
        """Confirm and execute a UPI-standard payment."""
        pa = self.ids.send_receiver_input.text.strip().lower()
        amount_raw = self.ids.send_amount_input.text.strip()
        tn = self.ids.send_note_input.text.strip()

        if not pa:
            self.show_snackbar("Enter a UPI ID (e.g. name@simplebank) to pay via UPI.")
            return
        if '@' not in pa:
            self.show_snackbar("UPI Pay requires a UPI ID (e.g. rahul@simplebank). Use SEND for other identifiers.")
            return
        if not amount_raw:
            self.show_snackbar("Please enter the amount.")
            return

        try:
            amount = float(amount_raw)
            if amount <= 0:
                self.show_snackbar("Amount must be greater than ₹0.")
                return
        except ValueError:
            self.show_snackbar("Invalid amount.")
            return

        upi_uri_preview = f"upi://pay?pa={pa}&am={amount:.2f}&cu=INR"
        self.dialog = MDDialog(
            title="🔐 UPI Payment Confirm",
            text=f"Pay  ₹{amount:,.2f}  to  {pa}\n\nUPI URI:\n{upi_uri_preview}\n\nNote: {tn or 'None'}",
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(
                    text="PAY NOW",
                    md_bg_color=(0.55, 0.0, 0.55, 1),
                    on_release=lambda x: self.execute_upi_pay(pa, amount, tn)
                ),
            ],
        )
        self.dialog.open()

    def execute_upi_pay(self, pa, amount, tn):
        if self.dialog:
            self.dialog.dismiss()

        success, msg, data = api_service.send_money_upi(pa, amount, tn)
        self.show_snackbar(msg)
        if success:
            upi_ref = data.get('upi_ref', 'N/A') if data else 'N/A'
            self.ids.send_receiver_input.text = ""
            self.ids.send_amount_input.text = ""
            self.ids.send_note_input.text = ""
            self.ids.upi_lookup_label.text = ""
            self.refresh_home_data()
            # Show success with UPI ref
            Clock.schedule_once(
                lambda dt: self.show_snackbar(f"✅ UPI Ref: {upi_ref}"), 0.5
            )
            self.switch_tab('home_tab')

    def confirm_send_money(self):
        receiver = self.ids.send_receiver_input.text.strip()
        amount_raw = self.ids.send_amount_input.text.strip()
        note = self.ids.send_note_input.text.strip()

        if not receiver or not amount_raw:
            self.show_snackbar("Please enter receiver details and amount.")
            return

        try:
            amount = float(amount_raw)
            if amount <= 0:
                self.show_snackbar("Please enter an amount greater than ₹0.")
                return
        except ValueError:
            self.show_snackbar("Please enter a valid numeric amount.")
            return

        # Confirmation Dialog
        self.dialog = MDDialog(
            title="Confirm Transfer",
            text=f"You are sending ₹{amount:,.2f} to {receiver}.\nDo you want to proceed?",
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(
                    text="CONFIRM",
                    md_bg_color=(0.1, 0.4, 0.8, 1),
                    on_release=lambda x: self.execute_send_money(receiver, amount, note)
                ),
            ],
        )
        self.dialog.open()

    def execute_send_money(self, receiver, amount, note):
        if self.dialog:
            self.dialog.dismiss()

        success, msg, data = api_service.send_money(receiver, amount, note)
        self.show_snackbar(msg)
        if success:
            self.ids.send_receiver_input.text = ""
            self.ids.send_amount_input.text = ""
            self.ids.send_note_input.text = ""
            self.ids.upi_lookup_label.text = ""
            self.refresh_home_data()
            self.switch_tab('home_tab')

    def show_deposit_dialog(self):
        self.show_amount_input_dialog(
            title="Demo Deposit",
            prompt="Enter amount to add (Demo Money):",
            button_text="DEPOSIT",
            callback=self.execute_deposit
        )

    def execute_deposit(self, amount):
        success, msg, data = api_service.deposit(amount)
        self.show_snackbar(msg)
        if success:
            self.refresh_home_data()

    def show_withdraw_dialog(self):
        self.show_amount_input_dialog(
            title="Demo Withdraw",
            prompt="Enter amount to withdraw:",
            button_text="WITHDRAW",
            callback=self.execute_withdraw
        )

    def execute_withdraw(self, amount):
        
        success, msg, data = api_service.withdraw(amount)
        self.show_snackbar(msg)
        if success:
            self.refresh_home_data()

    def show_amount_input_dialog(self, title, prompt, button_text, callback):
        field = Builder.load_string('''
MDTextField:
    hint_text: "Amount (₹)"
    input_filter: "float"
    mode: "rectangle"
''')
        
        def on_confirm(x):
            try:
                amt = float(field.text.strip())
                if amt <= 0:
                    self.show_snackbar("Amount must be greater than ₹0.")
                    return
                dialog.dismiss()
                callback(amt)
            except ValueError:
                self.show_snackbar("Please enter a valid numeric amount.")

        dialog = MDDialog(
            title=title,
            type="custom",
            content_cls=field,
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: dialog.dismiss()),
                MDRaisedButton(text=button_text, md_bg_color=(0.1, 0.4, 0.8, 1), on_release=on_confirm),
            ],
        )
        dialog.open()

    def copy_bank_id(self):
        Clipboard.copy(self.ids.receive_demo_upi.text.replace("UPI ID: ", ""))
        self.show_snackbar("UPI ID copied to clipboard!")

    def copy_acc_details(self):
        text = f"{self.ids.receive_acc_no.text} | {self.ids.receive_ifsc.text}"
        Clipboard.copy(text)
        self.show_snackbar("Bank Account details copied to clipboard!")

    def show_tx_detail(self, tx):
        upi_ref_line = f"UPI Ref: {tx.get('upi_ref', 'N/A')}\n" if tx.get('upi_ref') else ""
        sender_upi = tx.get('sender_upi', '')
        receiver_upi = tx.get('receiver_upi', '')
        upi_info = ""
        if sender_upi:
            upi_info += f"From UPI: {sender_upi}\n"
        if receiver_upi:
            upi_info += f"To UPI:   {receiver_upi}\n"

        dialog = MDDialog(
            title="Transaction Receipt",
            text=f"ID: {tx['transaction_id']}\n"
                 f"{upi_ref_line}"
                 f"Type: {tx['transaction_type']}\n"
                 f"Amount: ₹{tx['amount']:,.2f}\n"
                 f"Status: {tx['status']}\n"
                 f"{upi_info}"
                 f"Description: {tx.get('description') or 'N/A'}\n"
                 f"Date: {tx['created_at']}",
            buttons=[
                MDFlatButton(text="CLOSE", on_release=lambda x: dialog.dismiss()),
            ],
        )
        dialog.open()

    def show_change_password_dialog(self):
        self.show_snackbar("To change password, use Profile Settings.")

    def show_info_dialog(self):
        dialog = MDDialog(
            title="Educational Demo App",
            text="This is a simulated mobile banking application built with FastAPI and KivyMD. No real monetary transactions take place.",
            buttons=[MDFlatButton(text="OK", on_release=lambda x: dialog.dismiss())]
        )
        dialog.open()

    def do_logout(self):
        api_service.logout()
        self.show_snackbar("Logged out successfully.")
        self.manager.transition = SlideTransition(direction='right')
        self.manager.current = 'login'

    def show_snackbar(self, text):
        show_toast(text)

class SimpleBankingApp(MDApp):
    def build(self):
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.theme_style = "Light"
        return Builder.load_string(KV)

if __name__ == '__main__':
    SimpleBankingApp().run()
