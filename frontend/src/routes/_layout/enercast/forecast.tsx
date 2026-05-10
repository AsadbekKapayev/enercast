import { createFileRoute } from "@tanstack/react-router"
import { BarChart3, Loader2 } from "lucide-react"
import { useEffect, useState } from "react"
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts"
import { toast } from "sonner"

import { EnerCastService } from "@/client/sdk.gen"
import type {
  ForecastPoint,
  TrainingRequestPublic,
} from "@/client/schemas.gen"
import { Button } from "@/components/ui/button"

export const Route = createFileRoute("/_layout/enercast/forecast")({
  component: EnerCastForecast,
})

const PERIODS = [
  { label: "1d", days: 1 },
  { label: "3d", days: 3 },
  { label: "7d", days: 7 },
  { label: "2 weeks", days: 14 },
]

function EnerCastForecast() {
  const [models, setModels] = useState<TrainingRequestPublic[]>([])
  const [selectedModel, setSelectedModel] =
    useState<TrainingRequestPublic | null>(null)
  const [forecastData, setForecastData] = useState<ForecastPoint[]>([])
  const [selectedDays, setSelectedDays] = useState(1)
  const [isLoadingModels, setIsLoadingModels] = useState(true)
  const [isLoadingForecast, setIsLoadingForecast] = useState(false)

  useEffect(() => {
    async function loadModels() {
      try {
        const response = await EnerCastService.readTrainingRequests()
        // const readyModels = response.data.filter(
        //   (model) => model.status === "Ready",
        // )

        setModels(response.data)
      } catch {
        toast.error("Could not load models")
      } finally {
        setIsLoadingModels(false)
      }
    }

    loadModels()
  }, [])

  async function loadForecast(model: TrainingRequestPublic, days: number) {
    setIsLoadingForecast(true)

    try {
      const response = await EnerCastService.forecast({
        trainingRequestId: model.id,
        days,
      })

      setForecastData(response.data)
      setSelectedDays(days)
    } catch {
      toast.error("Could not load forecast")
      setForecastData([])
    } finally {
      setIsLoadingForecast(false)
    }
  }

  async function handleSelectModel(model: TrainingRequestPublic) {
    setSelectedModel(model)
    await loadForecast(model, 1)
  }

  async function handleChangePeriod(days: number) {
    if (!selectedModel) return
    await loadForecast(selectedModel, days)
  }

  return (
    <div className="mx-auto flex w-full max-w-6xl flex-col gap-8 p-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">
          EnerCast Forecast
        </h1>
        <p className="mt-2 text-muted-foreground">
          Select a trained model and view predicted energy consumption.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-[320px_1fr]">
        <div className="rounded-xl border bg-card text-card-foreground shadow-sm">
          <div className="border-b p-5">
            <h2 className="text-lg font-semibold">My trained models</h2>
            <p className="mt-1 text-sm text-muted-foreground">
              Only models with Ready status are shown.
            </p>
          </div>

          <div className="space-y-3 p-4">
            {isLoadingModels && (
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Loader2 className="size-4 animate-spin" />
                Loading models...
              </div>
            )}

            {!isLoadingModels && models.length === 0 && (
              <p className="text-sm text-muted-foreground">
                No ready models found.
              </p>
            )}

            {models.map((model) => (
              <button
                key={model.id}
                type="button"
                onClick={() => handleSelectModel(model)}
                className={`w-full rounded-lg border p-4 text-left transition hover:bg-muted ${
                  selectedModel?.id === model.id
                    ? "border-primary bg-muted"
                    : "bg-background"
                }`}
              >
                <div className="font-medium">{model.name}</div>
                <div className="mt-1 text-xs text-muted-foreground">
                  Status: {model.status}
                </div>

                {model.rmse != null && (
                  <div className="mt-2 text-xs text-muted-foreground">
                    RMSE: {model.rmse.toFixed(3)}
                  </div>
                )}

                {model.r2_score != null && (
                  <div className="text-xs text-muted-foreground">
                    R²: {model.r2_score.toFixed(3)}
                  </div>
                )}
              </button>
            ))}
          </div>
        </div>

        <div className="rounded-xl border bg-card text-card-foreground shadow-sm">
          <div className="flex items-start justify-between gap-4 border-b p-5">
            <div className="flex items-start gap-4">
              <div className="rounded-lg bg-muted p-3">
                <BarChart3 className="size-6" />
              </div>

              <div>
                <h2 className="text-lg font-semibold">
                  {selectedModel
                    ? selectedModel.name
                    : "Energy consumption forecast"}
                </h2>
                <p className="mt-1 text-sm text-muted-foreground">
                  {selectedModel
                    ? "Forecast is generated using the selected Random Forest model."
                    : "Select a model to see prediction results."}
                </p>
              </div>
            </div>
          </div>

          <div className="space-y-6 p-5">
            {selectedModel && (
              <div className="flex flex-wrap gap-2">
                {PERIODS.map((period) => (
                  <Button
                    key={period.days}
                    type="button"
                    variant={
                      selectedDays === period.days ? "default" : "outline"
                    }
                    disabled={isLoadingForecast}
                    onClick={() => handleChangePeriod(period.days)}
                  >
                    {period.label}
                  </Button>
                ))}
              </div>
            )}

            {isLoadingForecast && (
              <div className="flex h-80 items-center justify-center gap-2 text-muted-foreground">
                <Loader2 className="size-5 animate-spin" />
                Loading forecast...
              </div>
            )}

            {!isLoadingForecast && !selectedModel && (
              <div className="flex h-80 items-center justify-center text-sm text-muted-foreground">
                Please select a ready model from the left side.
              </div>
            )}

            {!isLoadingForecast && selectedModel && forecastData.length > 0 && (
              <div className="h-96 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={forecastData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis
                      dataKey="time"
                      tickFormatter={(value) => {
                        const date = new Date(value)

                        if (selectedDays === 1) {
                          return date.toLocaleTimeString([], {
                            hour: "2-digit",
                            minute: "2-digit",
                          })
                        }

                        return `${date.getDate()} ${date.toLocaleString("en-US", {
                          month: "short",
                        })}`
                      }}
                    />
                    <YAxis />
                    <Tooltip />
                    <Line
                      type="monotone"
                      dataKey="predicted_energy"
                      strokeWidth={2}
                      dot={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}

            {!isLoadingForecast && selectedModel && forecastData.length === 0 && (
              <div className="flex h-80 items-center justify-center text-sm text-muted-foreground">
                No forecast data available.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}