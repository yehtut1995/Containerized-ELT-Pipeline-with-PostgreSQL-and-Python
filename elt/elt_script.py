import os
import subprocess
import time

def wait_for_postgres(host, max_retries=10, delay_seconds=5):
    retries = 0
    while retries < max_retries:
        try:
            result = subprocess.run(
                ['pg_isready', '-h', host],
                check=True,
                capture_output=True,
                text=True
            )
            if 'accepting connections' in result.stdout:
                print(f"Successfully connected to PostgreSQL at {host}")
                return True

        except subprocess.CalledProcessError as e:
            print(f"Error occurred while checking PostgreSQL status on {host}: {e}")
            retries += 1
            print(f"Retrying in {delay_seconds} seconds...(Attempt {retries}/{max_retries})")
            time.sleep(delay_seconds)

    print("Max retries reached. Exit.")
    return False

# Configuration for the source PostgreSQL database
source_config = {
    'dbname': 'source_db',
    'user': 'postgres',
    'password': 'secret',
    # Use the service name from docker-compose as the hostname
    'host': 'source_postgres'
}

# Configuration for the destination PostgreSQL database
destination_config = {
    'dbname': 'destination_db',
    'user': 'postgres',
    'password': 'secret',
    # Use the service name from docker-compose as the hostname
    'host': 'destination_postgres'
}

for host in (source_config['host'], destination_config['host']):
    if not wait_for_postgres(host=host):
        exit(1)

print("Starting ELT script...")

# Use pg_dump to dump the source database to a SQL file
dump_command = [
    'pg_dump',
    '-h', source_config['host'],
    '-U', source_config['user'],
    '-d', source_config['dbname'],
    '-f', 'data_dump.sql',
    '-w'  # Do not prompt for password
]

# Set the PGPASSWORD environment variable to avoid password prompt
subprocess_env = os.environ.copy()
subprocess_env['PGPASSWORD'] = source_config['password']

# Execute the dump command
subprocess.run(dump_command, env=subprocess_env, check=True)

# Use psql to load the dumped SQL file into the destination database
load_command = [
    'psql',
    '-h', destination_config['host'],
    '-U', destination_config['user'],
    '-d', destination_config['dbname'],
    '-a', '-f', 'data_dump.sql'
]

# Set the PGPASSWORD environment variable for the destination database
subprocess_env = os.environ.copy()
subprocess_env['PGPASSWORD'] = destination_config['password']

# Execute the load command
subprocess.run(load_command, env=subprocess_env, check=True)

print("Ending ELT script...")
