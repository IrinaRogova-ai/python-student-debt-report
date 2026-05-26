import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime, timedelta

# =====================================
# Подключение к Google Sheets
# =====================================
scope = [
    'https://www.googleapis.com/auth/spreadsheets.readonly',
    'https://www.googleapis.com/auth/drive'
]
creds = ServiceAccountCredentials.from_json_keyfile_name('creds.json', scope)
client = gspread.authorize(creds)

# =====================================
# Получение данных
# =====================================
sheet1 = client.open("Installments").worksheet("Лист1")
sheet2 = client.open("Installments").worksheet("Лист2")
sheet3 = client.open("Installments").worksheet("Лист3")

sheet1_data = sheet1.get_all_records()
sheet2_data = sheet2.get_all_records()
sheet3_data = sheet3.get_all_records()

# =====================================
# Дата проверки
# =====================================
CHECK_DATE = datetime(2023, 3, 1)

# =====================================
# Функция генерации отчета
# =====================================
def generate_report(sheet1, sheet2, sheet3):
    payments_dates = {}
    payments_amounts = {}

    for row in sheet2:
        payments_dates[row['student_id']] = row
    for row in sheet3:
        payments_amounts[row['student_id']] = row

    with open("student_debt_report.txt", "w", encoding="utf-8") as file:
        for student in sheet1:
            if student['installment'] == 'Y':
                student_id = student['student_id']
                name = student['student_name']
                payment_info = payments_dates.get(student_id)
                amount_info = payments_amounts.get(student_id)

                if not payment_info or not amount_info:
                    continue

                payment_date = datetime.strptime(
                    payment_info['expected_payment_date'], "%d.%m.%Y"
                )
                payment_amount = int(amount_info['one-time_payment'])
                left_to_pay = int(amount_info['left_to_pay'])

                debt_count = 0
                while payment_date < CHECK_DATE:
                    debt_count += 1
                    payment_date += timedelta(days=183)

                total_debt = min(debt_count * payment_amount, left_to_pay)

                # временно добавь это в generate_report перед записью в файл
                if student_id == 223:
                    print(f"debt_count: {debt_count}")
                    print(f"payment_amount: {payment_amount}")
                    print(f"left_to_pay: {left_to_pay}")
                    print(f"total_debt: {total_debt}")

                if total_debt > 0:
                    file.write(
                        f"Студент {name} - долг {total_debt} рублей\n"
                    )