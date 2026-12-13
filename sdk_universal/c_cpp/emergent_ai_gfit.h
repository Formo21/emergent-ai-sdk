/*
 * Emergent AI Core — Universal C99 Native ABI Header (v6.5.0)
 * Engine-Agnostic: Unity (C#), Unreal Engine (C++), Godot (GDExtension),
 * Python (ctypes), Node.js (FFI), WebAssembly (WASM), ROS 2, Robotics & Embedded MCUs.
 *
 * Lead Author & Primary Inventor:
 * Gabriel Oscar Casco <omegavirtualmachine@gmail.com>
 * Independent Scientific Researcher, Formosa, Argentina
 */

#ifndef EMERGENT_AI_GFIT_H
#define EMERGENT_AI_GFIT_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct GfitHandle GfitHandle;

typedef struct GfitMetrics {
    double   ema_rmse;
    double   cont_rmse;
    double   best_ep_score;
    uint64_t total_obs;
    uint64_t cont_obs;
    uint32_t visited_cells;
    uint32_t active_pois;
    uint32_t last_action;
} GfitMetrics;

/* Channel Preprocessing Flags */
#define GFIT_FLAG_ANGULAR_RAD   1u
#define GFIT_FLAG_AUTO_SCALE    2u
#define GFIT_FLAG_WELFORD_NORM  4u
#define GFIT_FLAG_NO_COULOMB    8u
#define GFIT_FLAG_GEAR_ZERO    16u

/* Declarative Channel Roles for gfit_define_channel() */
#define GFIT_ROLE_RAW           0u
#define GFIT_ROLE_COST          1u  /* Minimize (gw > 0); auto-Welford if min >= max */
#define GFIT_ROLE_CLEARANCE     2u  /* Maximize + Coulomb barrier (gw < 0) */
#define GFIT_ROLE_PROGRESS      3u  /* Maximize without Coulomb barrier */
#define GFIT_ROLE_ANGLE_RAD     4u  /* Wrap +-pi */
#define GFIT_ROLE_CONTEXT_ONLY  5u  /* State context only (gw = 0) */
#define GFIT_ROLE_GEAR_SIGN     6u  /* Strict 0.0 boundary in continuous context */

/* Offline License Tiers */
#define GFIT_TIER_LITE          0u
#define GFIT_TIER_PRO           1u
#define GFIT_TIER_STUDIO        2u
#define GFIT_TIER_OEM           3u

/* --- Version & Offline Asymmetric Ed25519 Licensing --- */
uint32_t gfit_version(void);
int32_t  gfit_is_pro(void);
int32_t  gfit_license_activate(const char* key_utf8);
int32_t  gfit_license_deactivate(void);
int32_t  gfit_license_status(uint32_t* out_tier, uint64_t* out_exp_unix, uint32_t* out_max_agents);
int32_t  gfit_get_hwid(char* out_buf, uint32_t buf_len);

/* --- Lifecycle & Configuration --- */
GfitHandle* gfit_create(uint32_t obs_dim, uint32_t act_count, double risk_kappa, double explore_tau);
void        gfit_destroy(GfitHandle* ptr);
void        gfit_configure(GfitHandle* ptr, double risk_kappa, double explore_tau, double lambda_trace, double lr_min, double cell_size);
void        gfit_set_obs_bounds(GfitHandle* ptr, const double* min_ptr, const double* max_ptr, uint32_t dim);
void        gfit_set_channel_flags(GfitHandle* ptr, const uint32_t* flags_ptr, uint32_t dim);
void        gfit_define_channel(GfitHandle* ptr, uint32_t idx, uint32_t role, double min_v, double max_v);
int32_t     gfit_channel_relevance(const GfitHandle* ptr, double* out_scores_ptr, uint32_t dim);
void        gfit_set_robust_gate(GfitHandle* ptr, double huber_delta);
void        gfit_set_quant_mode(GfitHandle* ptr, uint32_t mode);
void        gfit_set_rollout_horizon(GfitHandle* ptr, uint32_t horizon);
void        gfit_set_beam_width(GfitHandle* ptr, uint32_t width);
void        gfit_set_macro_horizon(GfitHandle* ptr, uint32_t enabled);
uint32_t    gfit_macro_graph_edges(const GfitHandle* ptr);
void        gfit_set_rollback_mode(GfitHandle* ptr, uint32_t mode);
void        gfit_set_action_mask(GfitHandle* ptr, uint64_t valid_mask);
void        gfit_set_seed(GfitHandle* ptr, uint64_t seed);

/* --- Layer 1: Discrete Active Inference, Beam Search & World Model --- */
uint32_t gfit_decide(GfitHandle* ptr, const double* obs_ptr, const double* goal_weights_ptr);
double   gfit_observe(GfitHandle* ptr, const double* delta_ptr);
void     gfit_reinforce(GfitHandle* ptr, double reward_delta);
int32_t  gfit_episode_end(GfitHandle* ptr, double episode_score);
double   gfit_rmse(const GfitHandle* ptr);
int32_t  gfit_get_metrics(const GfitHandle* ptr, GfitMetrics* out);
int32_t  gfit_last_error(const GfitHandle* ptr);
int32_t  gfit_last_context_id(const GfitHandle* ptr);
uint32_t gfit_contexts_used(const GfitHandle* ptr);

/* --- Layer 2: Continuous 6-DOF, Hybrid & Layer 3 <-> Layer 2 Geodesic Control --- */
void   gfit_decide_continuous(GfitHandle* ptr, const double* obs_ptr, const double* grad_v_ptr, double* out_ctrl_ptr, uint32_t ctrl_dim);
double gfit_observe_continuous(GfitHandle* ptr, const double* ctrl_ptr, uint32_t ctrl_dim, const double* delta_obs_ptr);
void   gfit_decide_hybrid(GfitHandle* ptr, const double* obs_ptr, const double* goal_weights_ptr, const double* grad_v_ptr, double* out_ctrl_ptr, uint32_t ctrl_dim, uint32_t* out_act_ptr);
void   gfit_spatial_decide_continuous_2d(
           GfitHandle* ptr,
           double x, double y, double heading_rad, double vx, double vy,
           double target_x, double target_y, double target_heading,
           const double* obs_extra_ptr, uint32_t extra_dim,
           double* out_ctrl_2);

/* --- Layer 3: 3D Spatial Topological BFS & Key-Door Dependency Solver --- */
void     gfit_spatial_reset(GfitHandle* ptr, double cell_size);
uint32_t gfit_spatial_visit_3d(GfitHandle* ptr, double x, double y, double z, double bx, double by, double bz, int32_t has_block);
uint32_t gfit_spatial_visit(GfitHandle* ptr, double x, double y, double bx, double by, int32_t has_block);
void     gfit_set_inventory_mask(GfitHandle* ptr, uint64_t mask);
void     gfit_register_poi_3d(GfitHandle* ptr, uint32_t id, double x, double y, double z, uint32_t kind, uint32_t req_bit, int32_t resolved);
void     gfit_register_poi(GfitHandle* ptr, uint32_t id, double x, double y, uint32_t kind, uint32_t req_bit, int32_t resolved);
int32_t  gfit_spatial_query_3d(const GfitHandle* ptr, double x, double y, double z, double* out_dx, double* out_dy, double* out_dz);
int32_t  gfit_spatial_query(const GfitHandle* ptr, double x, double y, double* out_dx, double* out_dy);

/* --- Layer 4: Parallel Swarm Batch, Squad Memory Sync, Persistence & Live Directives --- */
void     gfit_decide_batch(GfitHandle* const* handles_ptr, const double* obs_flat_ptr, const double* gw_flat_ptr, uint32_t* out_acts_ptr, uint32_t count);
int32_t  gfit_squad_merge(GfitHandle* dst_ptr, const GfitHandle* src_ptr, double blend_alpha);
int32_t  gfit_save_memory(const GfitHandle* ptr, const char* path_ptr);
int32_t  gfit_load_memory(GfitHandle* ptr, const char* path_ptr);
uint32_t gfit_inject_directive(GfitHandle* ptr, const char* utf8_text, uint32_t* out_faction, uint64_t* out_hostile_mask, double* out_risk_kappa);

/* --- Native Zero-Alloc Sensor Pack --- */
void gfit_sensor_lidar_encode(const double* rays_ptr, uint32_t n_rays, double* out_4_ptr);
void gfit_sensor_lidar_360_encode(const double* rays_ptr, uint32_t n_rays, double* out_4_ptr);
void gfit_sensor_lidar_360_vel_encode(const double* rays_ptr, const double* vels_ptr, uint32_t n_rays, double* out_6_ptr);
void gfit_sensor_lidar_360_vel_heading_encode(const double* rays_ptr, const double* vels_ptr, uint32_t n_rays, double heading_rad, double* out_6_ptr);
void gfit_sensor_rgb_track(const uint8_t* rgb_ptr, const uint8_t* prev_rgb_ptr, uint32_t width, uint32_t height, uint8_t target_r, uint8_t target_g, uint8_t target_b, uint8_t tol, int32_t use_motion, double* out_4_ptr);
void gfit_sensor_rgb_ego_vision(const uint8_t* rgb_ptr, const uint8_t* prev_rgb_ptr, uint32_t width, uint32_t height, double ego_cx_norm, double ego_cy_norm, double heading_rad, double* out_10_ptr);
void gfit_sensor_imu_local(double dx, double dy, double heading_rad, double vx, double vy, double* out_4_ptr);

/* --- GFIT-SINDy v2: Autonomous Scientific Law & ODE Discovery (0 SGD, Buckingham-Pi, Log-Space, Pareto) --- */
int32_t gfit_discover_law(
    const double* x_flat, const double* y_ptr, uint32_t n_samples, uint32_t n_vars,
    const char* var_names_csv, const char* lhs_utf8, const int8_t* dims_flat, const int8_t* y_dim_5,
    uint32_t max_terms, char* out_json, uint32_t out_len);
int32_t gfit_discover_ode(
    const double* series_flat, uint32_t n_samples, uint32_t n_vars, double dt,
    uint32_t target_col, uint32_t order, const char* var_names_csv,
    uint32_t max_terms, char* out_json, uint32_t out_len);

/* --- Layer 5: Exact CDCL SAT, Bitmask CSP & Deep Alpha-Beta / PVS Search --- */
typedef uint32_t (*GfitGenMovesFn)(const uint8_t* state, uint32_t* out_moves, uint32_t max_moves);
typedef int32_t  (*GfitApplyMoveFn)(const uint8_t* state, uint32_t mv, uint8_t* out_next_state);
typedef int32_t  (*GfitEvalStateFn)(const uint8_t* state);
typedef uint64_t (*GfitHashStateFn)(const uint8_t* state);

int32_t  gfit_sat_solve(uint32_t n_vars, const int32_t* clauses_flat, uint32_t clauses_len, uint64_t max_conflicts, int32_t* out_model, uint64_t* out_stats_4);
int32_t  gfit_csp_solve_sudoku(int32_t* grid_inout, uint32_t n, uint32_t max_nodes, uint32_t* out_nodes, uint32_t* out_backtracks);
uint32_t gfit_alphabeta_decide(const uint8_t* state_ptr, uint32_t state_len, int32_t max_depth, uint64_t max_nodes, GfitGenMovesFn gen_moves, GfitApplyMoveFn apply_move, GfitEvalStateFn eval_state, GfitHashStateFn hash_state, int32_t* out_score, uint64_t* out_nodes);
int32_t  gfit_chess_best_move(const char* fen_utf8, int32_t max_depth, uint64_t max_nodes, char* out_uci, uint32_t out_len, int32_t* out_score, uint64_t* out_nodes);
int32_t  gfit_chess_observe_move(GfitHandle* ptr, const char* fen_utf8, const char* uci_utf8, double reward);
int32_t  gfit_chess_best_move_iae(const GfitHandle* ptr, const char* fen_utf8, int32_t max_depth, uint64_t max_nodes, char* out_uci, uint32_t out_len, int32_t* out_score, uint64_t* out_nodes);
int32_t  gfit_chess_train_nlms(const char* fen_utf8, double target_cp, double lr);
int32_t  gfit_chess_best_move_ex(const GfitHandle* ptr, const char* fen_utf8, int32_t max_depth, uint64_t max_nodes, uint32_t n_threads, uint32_t eval_mode, char* out_uci, uint32_t out_len, int32_t* out_score, uint64_t* out_nodes);

/* --- v7.0: Subgoal Landmark Planner, Cross-Domain Transfer & Native XAI --- */
int32_t  gfit_macro_subgoal_hint(const GfitHandle* ptr, uint32_t* out_subgoal_ctx, uint32_t* out_first_action, double* out_expected_value);
int32_t  gfit_transfer_structural_prior(GfitHandle* dst_ptr, const GfitHandle* src_ptr, double blend_alpha);
int32_t  gfit_explain_last_decision(const GfitHandle* ptr, char* out_json, uint32_t out_len);
int32_t  gfit_homeostasis_step(GfitHandle* ptr, double threat_signal, double integrity, double* out_temp, double* out_kappa);

#ifdef __cplusplus
}
#endif

#endif /* EMERGENT_AI_GFIT_H */
