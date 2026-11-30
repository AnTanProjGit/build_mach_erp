import httpx, asyncio

async def main():
    async with httpx.AsyncClient() as c:
        users = [
            ('admin@specialtech.ru', 'Admin123!'),
            ('director@specialtech.ru', 'Director123!'),
            ('fm.msk@specialtech.ru', 'FmMsk123!'),
            ('fm.kzn@specialtech.ru', 'FmKzn123!'),
            ('lawyer@specialtech.ru', 'Lawyer123!'),
            ('accountant@specialtech.ru', 'Acct123!'),
            ('sokolov.driver@specialtech.ru', 'Driver123!'),
        ]
        token = 'super-secret-bootstrap-token-change-me'
        for email, pwd in users:
            r = await c.post('http://backend:8000/api/v1/auth/bootstrap-password', json={'email': email, 'new_password': pwd, 'setup_token': token})
            print(f'{email}: {r.status_code} {r.json()}')

asyncio.run(main())
