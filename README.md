# fma-patient-stream-demo
Demonstration of the Function Model Architecture for patient vital sign instrument data collection

    •	“baseline_train_cost models retraining/validation/redeploy overhead”
    •	“fma_admit_cost models delta admission + validation”

# clone the repo

git clone https://github.com/<your-org>/fma-patient-stream-demo.git
cd fma-patient-stream-demo

# make helper scripts executable

chmod +x examples/run_small.sh
chmod +x examples/run_bigger.sh

# run a quick warm-path demo

./examples/run_small.sh

# run a larger warm-path demo

./examples/run_bigger.sh

OPTIONAL: run directly with Python

python3 -m fma_demo.run \
 --scenario warm \
 --n_inputs 200000 \
 --baseline_train_cost 10000 \
 --fma_admit_cost 50
