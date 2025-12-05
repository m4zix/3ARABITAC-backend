from fastapi import APIRouter

router = APIRouter(tags=["Author"])


@router.get("/")
def m4zix():
    return {
        "Author": "Mazen Ahmed Haroon",
        "Nickname": "M4ZiX",
        "Links": {
            "Website": "https://m4zix.github.io/",
            "LinkedIn": "https://www.linkedin.com/in/mazenahmedharoon/",
            "Email": "mazen.ahmed.haroon@gmail.com",
        },
    }
