{{- define "geo-service.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{/* The release name, prefixed to the chart name unless it already contains it */}}
{{- define "geo-service.fullname" -}}
{{- $name := include "geo-service.name" . -}}
{{- if .Values.fullnameOverride -}}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" -}}
{{- else if contains $name .Release.Name -}}
{{- .Release.Name | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}

{{- define "geo-service.selectorLabels" -}}
app.kubernetes.io/name: {{ include "geo-service.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}

{{- define "geo-service.labels" -}}
{{ include "geo-service.selectorLabels" . }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end -}}

{{- define "geo-service.serviceAccountName" -}}
{{- if .Values.serviceAccount.create -}}
{{- default (include "geo-service.fullname" .) .Values.serviceAccount.name -}}
{{- else -}}
{{- default "default" .Values.serviceAccount.name -}}
{{- end -}}
{{- end -}}

{{- define "geo-service.image" -}}
{{- printf "%s:%s" .Values.image.repository (default .Chart.AppVersion .Values.image.tag) -}}
{{- end -}}

{{/* Fails unless exactly one source of the MaxMind credentials is configured */}}
{{- define "geo-service.validateMaxmind" -}}
{{- $m := .Values.maxmind -}}
{{- $sources := 0 -}}
{{- if $m.existingSecret }}{{ $sources = add1 $sources }}{{ end -}}
{{- if $m.externalSecret.enabled }}{{ $sources = add1 $sources }}{{ end -}}
{{- if or $m.accountId $m.licenseKey }}{{ $sources = add1 $sources }}{{ end -}}
{{- if ne (int $sources) 1 -}}
{{- fail "Set exactly one of maxmind.existingSecret, maxmind.externalSecret.enabled or maxmind.accountId + maxmind.licenseKey" -}}
{{- end -}}
{{- end -}}

{{- define "geo-service.secretName" -}}
{{- default (include "geo-service.fullname" .) .Values.maxmind.existingSecret -}}
{{- end -}}

{{/* Everything the init container and the updater have in common */}}
{{- define "geo-service.updater" -}}
image: {{ include "geo-service.image" . | quote }}
imagePullPolicy: {{ .Values.image.pullPolicy }}
securityContext:
  {{- toYaml .Values.securityContext | nindent 2 }}
resources:
  {{- toYaml .Values.updater.resources | nindent 2 }}
env:
  - name: MAXMIND_ACCOUNT_ID
    valueFrom:
      secretKeyRef:
        name: {{ include "geo-service.secretName" . }}
        key: {{ .Values.maxmind.accountIdKey }}
  - name: MAXMIND_LICENSE_KEY
    valueFrom:
      secretKeyRef:
        name: {{ include "geo-service.secretName" . }}
        key: {{ .Values.maxmind.licenseKeyKey }}
  {{- with .Values.extraEnv }}
  {{- toYaml . | nindent 2 }}
  {{- end }}
volumeMounts:
  - name: geodata
    mountPath: /usr/share/GeoIP
  - name: updater-tmp
    mountPath: /tmp
{{- end -}}
