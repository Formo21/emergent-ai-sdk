// Emergent AI Core v6.0 — Unreal Engine 5 C++ Implementation
#include "EmergentAICoreComponent.h"

UEmergentAICoreComponent::UEmergentAICoreComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
}

void UEmergentAICoreComponent::BeginPlay()
{
    Super::BeginPlay();
    if (!OfflineLicenseKey.IsEmpty())
    {
        ActivateOfflineLicense(OfflineLicenseKey);
    }
    Handle = gfit_create(
        static_cast<uint32_t>(ObservationDimensions),
        static_cast<uint32_t>(DiscreteActionCount),
        1.2, 0.16);
    if (Handle)
    {
        gfit_set_quant_mode(Handle, 2);
        gfit_set_rollout_horizon(Handle, static_cast<uint32_t>(RolloutHorizon));
        gfit_set_beam_width(Handle, static_cast<uint32_t>(BeamWidth));
    }
}

void UEmergentAICoreComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (Handle)
    {
        gfit_destroy(Handle);
        Handle = nullptr;
    }
    Super::EndPlay(EndPlayReason);
}

int32 UEmergentAICoreComponent::DecideDiscrete(const TArray<double>& Obs, const TArray<double>& GoalWeights)
{
    if (!Handle || Obs.Num() < ObservationDimensions || GoalWeights.Num() < ObservationDimensions) return 0;
    return static_cast<int32>(gfit_decide(Handle, Obs.GetData(), GoalWeights.GetData()));
}

double UEmergentAICoreComponent::ObserveDiscrete(const TArray<double>& DeltaObs)
{
    if (!Handle || DeltaObs.Num() < ObservationDimensions) return -1.0;
    return gfit_observe(Handle, DeltaObs.GetData());
}

void UEmergentAICoreComponent::Reinforce(double RewardDelta)
{
    if (Handle) gfit_reinforce(Handle, RewardDelta);
}

FVector2D UEmergentAICoreComponent::SpatialDecideContinuous2D(
    FVector2D Pos, double HeadingRad, FVector2D Vel,
    FVector2D TargetPos, double TargetHeadingRad)
{
    if (!Handle) return FVector2D::ZeroVector;
    double Ctrl[2] = {0.0, 0.0};
    gfit_spatial_decide_continuous_2d(
        Handle, Pos.X, Pos.Y, HeadingRad, Vel.X, Vel.Y,
        TargetPos.X, TargetPos.Y, TargetHeadingRad, nullptr, 0, Ctrl);
    return FVector2D(Ctrl[0], Ctrl[1]);
}

int32 UEmergentAICoreComponent::ActivateOfflineLicense(const FString& Key)
{
    return gfit_license_activate(TCHAR_TO_UTF8(*Key));
}

int32 UEmergentAICoreComponent::DeactivateOfflineLicense()
{
    return gfit_license_deactivate();
}
