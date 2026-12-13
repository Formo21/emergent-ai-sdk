// Emergent AI Core v6.5.0 — Unreal Engine 5 C++ ActorComponent Wrapper
// Links directly against emergent_ai_gfit.h + emergent_ai_gfit.dll / .so / .dylib
// Lead Author: Gabriel Oscar Casco <omegavirtualmachine@gmail.com>
// Independent Researcher, Formosa, Argentina

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "../c_cpp/emergent_ai_gfit.h"
#include "EmergentAICoreComponent.generated.h"

UCLASS(ClassGroup=(AI), meta=(BlueprintSpawnableComponent))
class UEmergentAICoreComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UEmergentAICoreComponent();

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="EmergentAI|Core", meta=(ClampMin="1", ClampMax="256"))
    int32 ObservationDimensions = 6;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="EmergentAI|Core", meta=(ClampMin="2", ClampMax="32"))
    int32 DiscreteActionCount = 8;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="EmergentAI|Planning", meta=(ClampMin="1", ClampMax="20"))
    int32 RolloutHorizon = 3;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="EmergentAI|Planning", meta=(ClampMin="1", ClampMax="8"))
    int32 BeamWidth = 1;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="EmergentAI|License")
    FString OfflineLicenseKey;

    UFUNCTION(BlueprintCallable, Category="EmergentAI")
    int32 DecideDiscrete(const TArray<double>& Obs, const TArray<double>& GoalWeights);

    UFUNCTION(BlueprintCallable, Category="EmergentAI")
    double ObserveDiscrete(const TArray<double>& DeltaObs);

    UFUNCTION(BlueprintCallable, Category="EmergentAI")
    void Reinforce(double RewardDelta);

    UFUNCTION(BlueprintCallable, Category="EmergentAI")
    FVector2D SpatialDecideContinuous2D(
        FVector2D Pos, double HeadingRad, FVector2D Vel,
        FVector2D TargetPos, double TargetHeadingRad);

    UFUNCTION(BlueprintCallable, Category="EmergentAI|License")
    static int32 ActivateOfflineLicense(const FString& Key);

    UFUNCTION(BlueprintCallable, Category="EmergentAI|License")
    static int32 DeactivateOfflineLicense();

protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
    GfitHandle* Handle = nullptr;
};
