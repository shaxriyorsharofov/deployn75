import re
from rest_framework import status
from rest_framework.exceptions import ValidationError


email_regex = re.compile(
    r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
)

phone_regex = re.compile(
    r'^998([378]{2}|(9[013-57-9]))\d{7}$'
)

username_regex = re.compile(
    r"/^[a-z\d](?:[a-z\d]|-(?=[a-z\d])){0,38}$/i"
)


def check_email_or_phone(user_input):
    if re.fullmatch(email_regex, user_input):
        return 'email'

    elif re.fullmatch(phone_regex, user_input):
        return 'phone'

    else:
        raise ValidationError({
            'status': status.HTTP_400_BAD_REQUEST,
            'message': "Email yoki telefon raqamingiz xato kiritilgan"
        })
        

def check_email_or_phone_or_username(user_input):
    if re.fullmatch(email_regex, user_input):
        return 'email'

    elif re.fullmatch(phone_regex, user_input):
        return 'phone'
    elif re.fullmatch(username_regex, user_input):
        return 'username'

    else:
        raise ValidationError({
            'status': status.HTTP_400_BAD_REQUEST,
            'message': "Login xato kiritilgan"
        })