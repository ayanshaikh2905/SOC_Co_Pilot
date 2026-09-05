import asyncio
import asyncpg

async def main():
    try:
        # Connect to default postgres DB
        conn = await asyncpg.connect("postgresql://postgres:ShaikhAY%4029@localhost:5432/postgres")
        print("Successfully connected to host PostgreSQL on port 5432!")

        # Check if SOC_COPILOT DB exists
        databases = await conn.fetch("SELECT datname FROM pg_database;")
        db_names = [d['datname'] for d in databases]
        print("Existing databases:", db_names)

        if "SOC_COPILOT" not in db_names and "soc_copilot" not in db_names:
            print("Creating database SOC_COPILOT...")
            await conn.execute('CREATE DATABASE "SOC_COPILOT";')
            print("Database SOC_COPILOT created successfully!")
        else:
            print("Database SOC_COPILOT already exists!")

        await conn.close()
    except Exception as e:
        print("Database connection error:", e)

if __name__ == "__main__":
    asyncio.run(main())
