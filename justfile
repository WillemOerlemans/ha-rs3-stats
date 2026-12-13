# Map met de HA-config in de Advanced SSH-app (controleer: ssh homeassistant ls /homeassistant)
ha_config := '/homeassistant'

# Show the available recipes
default:
    @just --list

# Run the checks, fastest first
check:
    uv run ruff format
    uv run ruff check --fix
    uv run mypy
    # uv run pytest   # aanzetten zodra er een tests/-map is (zonder tests faalt pytest)

# Copy custom_components/rs3 to Home Assistant (restart HA afterwards)
deploy:
    tar -C custom_components --exclude=__pycache__ -cf - rs3 \
        | ssh homeassistant 'sudo mkdir -p {{ha_config}}/custom_components && sudo rm -rf {{ha_config}}/custom_components/rs3 && sudo tar -C {{ha_config}}/custom_components -xf -'
    @echo 'Gekopieerd. Herstart HA: Instellingen > Systeem > Herstarten.'
