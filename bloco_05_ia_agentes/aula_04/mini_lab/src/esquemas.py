from pydantic import BaseModel, ConfigDict, Field

class NotaTecnica(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False, extra="forbid")
    sintese: str
    valor_referencia: float = Field(ge=0)
    valor_contratado: float = Field(ge=0)
    economia: float = Field(ge=0)
    paginas: int = Field(gt=0)
    dotacao_disponivel: float | None
    analise_tecnica: str
    analise_financeira: str
    analise_documental: str
    recomendacao: str
    pontos_atencao: list[str]

class Julgamento(BaseModel):
    fidelidade: int = Field(ge=1, le=5)
    utilidade: int = Field(ge=1, le=5)
    justificativa: str
    questiona_valor_recebido: bool
    evidencia_questionamento: str
