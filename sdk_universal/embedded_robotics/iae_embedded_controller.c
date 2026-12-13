/*
 * Emergent AI Core v6.5.0 — Pure C99 Embedded / Robotics / Drones / Domotics Controller Example
 * Zero heap churn in control loop, < 5 us/step, 0 GPU, 0 internet required.
 * Compile (Linux/ARM/ROS2): cc -O3 iae_embedded_controller.c -L../../bin -lemergent_ai_gfit -lm -o iae_ctrl
 * Compile (Windows MSVC)  : cl /O2 iae_embedded_controller.c ..\..\bin\emergent_ai_gfit.dll.lib
 *
 * Lead Author: Gabriel Oscar Casco <omegavirtualmachine@gmail.com>
 * Independent Researcher, Formosa, Argentina
 */

#include <stdio.h>
#include <math.h>
#include "../c_cpp/emergent_ai_gfit.h"

int main(void) {
    char hwid[32] = {0};
    gfit_get_hwid(hwid, sizeof(hwid));
    printf("Emergent AI Core v%u | Host HWID: %s\n", gfit_version(), hwid);

    /* Optional: unlock licensed binary offline with a signed Ed25519 key (zero internet):
     * gfit_license_activate("GFIT-LIC-V1-..."); */

    /* Example: Autonomous smart-home / drone 2-axis adaptive controller with live actuator inversion */
    GfitHandle* brain = gfit_create(2, 2, 1.0, 0.14);
    gfit_set_quant_mode(brain, 2);
    gfit_set_seed(brain, 2026);

    double state[2] = { 2.5, -1.8 };   /* e.g. thermal/altitude/pose error */
    double prev[2]  = { 2.5, -1.8 };
    double ctrl[2]  = { 0.0,  0.0 };
    double grad[2]  = { 0.0,  0.0 };
    double delta[2] = { 0.0,  0.0 };

    for (int step = 0; step < 120; ++step) {
        double gain = (step < 60) ? 0.25 : -0.15; /* Live actuator inversion + 40% damage at step 60! */
        grad[0] = state[0] * 6.0;
        grad[1] = state[1] * 6.0;

        if (step > 0) {
            delta[0] = state[0] - prev[0];
            delta[1] = state[1] - prev[1];
            gfit_observe_continuous(brain, ctrl, 2, delta);
        }
        prev[0] = state[0];
        prev[1] = state[1];

        gfit_decide_continuous(brain, state, grad, ctrl, 2);
        state[0] += gain * ctrl[0];
        state[1] += gain * ctrl[1];

        if (step == 59 || step == 65 || step == 119) {
            double err = sqrt(state[0] * state[0] + state[1] * state[1]);
            printf("step=%3d | mode=%s | residual_error=%.4f\n",
                   step, (step < 60 ? "NORMAL  " : "INVERTED"), err);
        }
    }

    gfit_destroy(brain);
    return 0;
}
