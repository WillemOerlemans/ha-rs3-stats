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
    uv run pytest

# Copy custom_components/rs3 to Home Assistant (restart HA afterwards)
deploy:
    tar -C custom_components --exclude=__pycache__ -cf - rs3 \
        | ssh homeassistant 'sudo mkdir -p {{ha_config}}/custom_components && sudo rm -rf {{ha_config}}/custom_components/rs3 && sudo tar -C {{ha_config}}/custom_components -xf -'
    @echo 'Gekopieerd. Herstart HA: Instellingen > Systeem > Herstarten.'

# Copy custom_components/rs3 to the test HA on the NUC and restart it
deploy-test:
    tar -C custom_components --exclude=__pycache__ -cf - rs3 \
        | ssh intel-nuc 'rm -rf ~/ha-test/config/custom_components/rs3 && tar -C ~/ha-test/config/custom_components -xf -'
    ssh intel-nuc 'docker restart ha-test'
    @echo 'Test-HA herstart: http://100.97.109.22:8124 (even geduld, ~20 s)'

# Follow the test HA log, only lines about rs3 (Ctrl+C to stop)
log-test:
    ssh intel-nuc "docker logs -f --since 5m ha-test 2>&1 | grep --line-buffered -i rs3"
