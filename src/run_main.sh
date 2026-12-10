# 1. Start the SSH tunnel in the background (-f) for Ollama
ssh -f -N -L 11439:172.17.0.1:11434 amelanidelahoz@ollama.res.oicr.on.ca

# 2. Use uv to run your script
# 'uv run' will automatically handle the environment and dependencies
uv run llm_caller.py

# 3. Cleanup: Kill the tunnel after the script finishes
# This ensures ports are freed up on the compute node.
pkill -u $USER -f "ssh -f -N -L 11439"