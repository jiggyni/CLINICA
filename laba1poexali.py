import json
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import List, Optional



# 1. Класс Исключения

class ClinicError(Exception):
    """Базовое исключение поликлиники."""
    pass


class NotFoundError(ClinicError):
    """Ошибка, если объект не найден."""
    pass


class ValidationError(ClinicError):
    """Ошибка при неверных данных."""
    pass



# 2. Класс Пациенты

class Patient:
    def __init__(self, patient_id: int, name: str, age: int, phone: str):
        if age <= 0:
            raise ValidationError("Возраст должен быть положительным числом.")
        self.patient_id = patient_id
        self.name = name
        self.age = age
        self.phone = phone

    def to_dict(self) -> dict:
        """Сериализация в словарь для JSON/XML."""
        return {"id": self.patient_id, "name": self.name, "age": self.age, "phone": self.phone}

    def __str__(self):
        return f"Пациент {self.name}, {self.age} лет, тел: {self.phone}"



# 3. Класс Врачи

class Doctor:
    def __init__(self, doctor_id: int, name: str, specialization: str):
        self.doctor_id = doctor_id
        self.name = name
        self.specialization = specialization

    def to_dict(self) -> dict:
        return {"id": self.doctor_id, "name": self.name, "specialization": self.specialization}

    def __str__(self):
        return f"Врач {self.name}, спец: {self.specialization}"


#
# 4. Класс Приёмы
#
class Appointment:
    def __init__(self, appointment_id: int, patient_id: int, doctor_id: int, date_time: datetime):
        self.appointment_id = appointment_id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.date_time = date_time

    def to_dict(self) -> dict:
        return {
            "id": self.appointment_id,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "date_time": self.date_time.isoformat()
        }

    def __str__(self):
        return f"Приём #{self.appointment_id}: пациент {self.patient_id}, врач {self.doctor_id}, время {self.date_time}"


#
# 5. Класс Медкарты
#
class MedicalRecord:
    def __init__(self, record_id: int, patient_id: int, diagnosis: str, treatment: str):
        self.record_id = record_id
        self.patient_id = patient_id
        self.diagnosis = diagnosis
        self.treatment = treatment

    def to_dict(self) -> dict:
        return {
            "id": self.record_id,
            "patient_id": self.patient_id,
            "diagnosis": self.diagnosis,
            "treatment": self.treatment
        }

    def __str__(self):
        return f"Медкарта #{self.record_id}: диагноз {self.diagnosis}, лечение {self.treatment}"



# 6. Класс поликлиники

class Clinic:
    def __init__(self):
        self.patients: List[Patient] = []
        self.doctors: List[Doctor] = []
        self.appointments: List[Appointment] = []
        self.records: List[MedicalRecord] = []

    # Пациенты
    def add_patient(self, patient: Patient):
        self.patients.append(patient)

    def get_patient(self, patient_id: int) -> Patient:
        for p in self.patients:
            if p.patient_id == patient_id:
                return p
        raise NotFoundError("Пациент не найден.")

    def delete_patient(self, patient_id: int):
        self.patients = [p for p in self.patients if p.patient_id != patient_id]

    # Доктора
    def add_doctor(self, doctor: Doctor):
        self.doctors.append(doctor)

    def get_doctor(self, doctor_id: int) -> Doctor:
        for d in self.doctors:
            if d.doctor_id == doctor_id:
                return d
        raise NotFoundError("Врач не найден.")

    # Запись
    def add_record(self, record: MedicalRecord):
        self.records.append(record)

    def get_records_by_patient(self, patient_id: int) -> List[MedicalRecord]:
        return [r for r in self.records if r.patient_id == patient_id]

    # Назначения
    def add_appointment(self, appointment: Appointment):
        self.appointments.append(appointment)

    def list_appointments(self) -> List[Appointment]:
        return self.appointments


# =========================
# 7. Класс для работы с файлами
# =========================
class FileManager:
    @staticmethod
    def save_to_json(filename: str, clinic: Clinic):
        """Сохраняем все данные в JSON."""
        data = {
            "patients": [p.to_dict() for p in clinic.patients],
            "doctors": [d.to_dict() for d in clinic.doctors],
            "appointments": [a.to_dict() for a in clinic.appointments],
            "records": [r.to_dict() for r in clinic.records]
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    @staticmethod
    def load_from_json(filename: str, clinic: Clinic):
        """Загружаем данные из JSON."""
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
            for p in data.get("patients", []):
                clinic.add_patient(Patient(**p))
            for d in data.get("doctors", []):
                clinic.add_doctor(Doctor(**d))
        except FileNotFoundError:
            raise ClinicError("Файл JSON не найден.")

    @staticmethod
    def save_to_xml(filename: str, clinic: Clinic):
        """Сохраняем данные в XML."""
        root = ET.Element("clinic")

        def make_section(name: str, objects: list):
            section = ET.SubElement(root, name)
            for obj in objects:
                item = ET.SubElement(section, "item")
                for k, v in obj.to_dict().items():
                    ET.SubElement(item, k).text = str(v)

        make_section("patients", clinic.patients)
        make_section("doctors", clinic.doctors)
        make_section("appointments", clinic.appointments)
        make_section("records", clinic.records)

        tree = ET.ElementTree(root)
        tree.write(filename, encoding="utf-8", xml_declaration=True)


# Пример

if __name__ == "__main__":
    try:
        clinic = Clinic()

        # создаём пациентов и врачей
        p1 = Patient(1, "Иванов И.И.", 30, "89001234567")
        d1 = Doctor(1, "Петров П.П.", "терапевт")
        clinic.add_patient(p1)
        clinic.add_doctor(d1)

        # создаём приём и медкарту
        a1 = Appointment(1, 1, 1, datetime.now())
        r1 = MedicalRecord(1, 1, "ОРВИ", "чай, отдых, постельный режим")
        clinic.add_appointment(a1)
        clinic.add_record(r1)

        # сохраняем в файлы
        FileManager.save_to_json("clinic.json", clinic)
        FileManager.save_to_xml("clinic.xml", clinic)

        print("Данные успешно сохранены в clinic.json и clinic.xml")

    except ClinicError as e:
        print("Ошибка:", e)
