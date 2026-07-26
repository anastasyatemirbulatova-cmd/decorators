from pprint import pprint
import csv
import re
from collections import defaultdict
from datetime import datetime
from functools import wraps


def logger(path):
    def __logger(old_function):
        @wraps(old_function)
        def new_function(*args, **kwargs):
            result = old_function(*args, **kwargs)
            with open(path, 'a', encoding='utf-8') as log_file:
                log_file.write(
                    f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | "
                    f"{old_function.__name__} | "
                    f"args: {args}, kwargs: {kwargs} | "
                    f"result: {result}\n"
                )
            return result
        return new_function
    return __logger


@logger('main.log')
def process_phonebook(input_path="phonebook_raw.csv", output_path="phonebook.csv"):
    with open(input_path, encoding="utf-8") as f:
        rows = csv.reader(f, delimiter=",")
        contacts_list = list(rows)

    pattern = re.compile(
        r"(\+7|8)\s*\(?(\d{3})\)?[\s-]*(\d{3})[\s-]*(\d{2})[\s-]*(\d{2})(?:\s*\(?(?:доб\.?|ext\.?)\s*(\d{4})\)?)?"
    )

    normalized_contacts = []

    for contact in contacts_list[1:]:
        contact = contact + [""] * (7 - len(contact))

        fio = " ".join(contact[:3]).split()
        lastname, firstname, surname = (fio + ["", "", ""])[:3]

        organization = contact[3]
        position = contact[4]
        phone = contact[5]
        email = contact[6]

        phone_match = pattern.search(phone)
        if phone_match:
            phone = f"+7({phone_match.group(2)}){phone_match.group(3)}-{phone_match.group(4)}-{phone_match.group(5)}"
            if phone_match.group(6):
                phone += f" доб.{phone_match.group(6)}"

        normalized_contacts.append([lastname, firstname, surname, organization, position, phone, email])

    merged = {}
    for contact in normalized_contacts:
        key = (contact[0], contact[1])
        if key not in merged:
            merged[key] = contact
        else:
            for i in range(7):
                if not merged[key][i]:
                    merged[key][i] = contact[i]

    contacts_list = [contacts_list[0]] + list(merged.values())

    with open(output_path, "w", encoding="utf-8", newline="") as f:
        datawriter = csv.writer(f, delimiter=",")
        datawriter.writerows(contacts_list)

    return output_path


if __name__ == "__main__":
    result = process_phonebook()
    pprint(result)