// Emergent AI Core v6.5.0 — Godot 4 GDExtension C++ Wrapper
// Drop into a Godot 4 GDExtension project alongside emergent_ai_gfit.h
// Lead Author: Gabriel Oscar Casco <omegavirtualmachine@gmail.com>
// Independent Researcher, Formosa, Argentina

#pragma once

#include <godot_cpp/classes/node.hpp>
#include <godot_cpp/variant/packed_float64_array.hpp>
#include <godot_cpp/variant/string.hpp>
#include "../c_cpp/emergent_ai_gfit.h"

namespace godot {

class EmergentAIAgent : public Node {
    GDCLASS(EmergentAIAgent, Node)

private:
    GfitHandle* handle = nullptr;
    int obs_dim = 6;
    int act_count = 8;

protected:
    static void _bind_methods() {
        ClassDB::bind_method(D_METHOD("initialize_brain", "obs_dim", "act_count", "risk", "curiosity"), &EmergentAIAgent::initialize_brain);
        ClassDB::bind_method(D_METHOD("define_channel", "idx", "role", "min_v", "max_v"), &EmergentAIAgent::define_channel);
        ClassDB::bind_method(D_METHOD("set_planning", "horizon", "beam_width"), &EmergentAIAgent::set_planning);
        ClassDB::bind_method(D_METHOD("decide_discrete", "obs", "goal_weights"), &EmergentAIAgent::decide_discrete);
        ClassDB::bind_method(D_METHOD("observe_discrete", "delta_obs"), &EmergentAIAgent::observe_discrete);
        ClassDB::bind_method(D_METHOD("reinforce", "reward_delta"), &EmergentAIAgent::reinforce);
        ClassDB::bind_method(D_METHOD("activate_license", "key"), &EmergentAIAgent::activate_license);
        ClassDB::bind_method(D_METHOD("deactivate_license"), &EmergentAIAgent::deactivate_license);
    }

public:
    ~EmergentAIAgent() override {
        if (handle) { gfit_destroy(handle); handle = nullptr; }
    }

    void initialize_brain(int p_obs_dim, int p_act_count, double risk = 1.2, double curiosity = 0.16) {
        if (handle) gfit_destroy(handle);
        obs_dim = p_obs_dim;
        act_count = p_act_count;
        handle = gfit_create((uint32_t)obs_dim, (uint32_t)act_count, risk, curiosity);
        if (handle) gfit_set_quant_mode(handle, 2);
    }

    void define_channel(int idx, int role, double min_v = 0.0, double max_v = 0.0) {
        if (handle) gfit_define_channel(handle, (uint32_t)idx, (uint32_t)role, min_v, max_v);
    }

    void set_planning(int horizon, int beam_width) {
        if (handle) {
            gfit_set_rollout_horizon(handle, (uint32_t)horizon);
            gfit_set_beam_width(handle, (uint32_t)beam_width);
        }
    }

    int decide_discrete(const PackedFloat64Array& obs, const PackedFloat64Array& gw) {
        if (!handle || obs.size() < obs_dim || gw.size() < obs_dim) return 0;
        return (int)gfit_decide(handle, obs.ptr(), gw.ptr());
    }

    double observe_discrete(const PackedFloat64Array& delta_obs) {
        if (!handle || delta_obs.size() < obs_dim) return -1.0;
        return gfit_observe(handle, delta_obs.ptr());
    }

    void reinforce(double reward_delta) {
        if (handle) gfit_reinforce(handle, reward_delta);
    }

    int activate_license(const String& key) {
        return gfit_license_activate(key.utf8().get_data());
    }

    int deactivate_license() {
        return gfit_license_deactivate();
    }
};

} // namespace godot
