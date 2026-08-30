"""Popula o banco com um provedor, certificação, temas e perguntas de
exemplo, para permitir testar o fluxo completo localmente.

Uso:
    python -m scripts.seed
"""
from app.infrastructure.db.models import (
    AnswerOptionModel,
    CertificationModel,
    ProviderModel,
    QuestionModel,
    TopicModel,
)
from app.infrastructure.db.session import SessionLocal, init_db


def run() -> None:
    init_db()
    db = SessionLocal()
    try:
        if db.query(ProviderModel).first():
            print("Banco já contém dados. Nada a fazer.")
            return

        aws = ProviderModel(name="AWS", slug="aws")
        db.add(aws)
        db.flush()

        cert = CertificationModel(provider_id=aws.id, name="AWS Certified Solutions Architect", code="SAA-C03")
        db.add(cert)
        db.flush()

        storage = TopicModel(certification_id=cert.id, name="Armazenamento")
        networking = TopicModel(certification_id=cert.id, name="Redes")
        db.add_all([storage, networking])
        db.flush()

        q1 = QuestionModel(
            certification_id=cert.id,
            topic_id=storage.id,
            statement="Qual serviço da AWS oferece armazenamento de objetos altamente durável?",
            correct_option_id=0,  # ajustado abaixo
            difficulty="easy",
            explanation="O Amazon S3 é o serviço de armazenamento de objetos da AWS.",
        )
        db.add(q1)
        db.flush()
        opt_s3 = AnswerOptionModel(question_id=q1.id, text="Amazon S3")
        opt_ebs = AnswerOptionModel(question_id=q1.id, text="Amazon EBS")
        opt_efs = AnswerOptionModel(question_id=q1.id, text="Amazon EFS")
        db.add_all([opt_s3, opt_ebs, opt_efs])
        db.flush()
        q1.correct_option_id = opt_s3.id

        q2 = QuestionModel(
            certification_id=cert.id,
            topic_id=networking.id,
            statement="Qual componente permite conectividade privada entre uma VPC e serviços AWS sem passar pela internet pública?",
            correct_option_id=0,
            difficulty="medium",
            explanation="Um VPC Endpoint permite acesso privado a serviços AWS sem tráfego pela internet pública.",
        )
        db.add(q2)
        db.flush()
        opt_endpoint = AnswerOptionModel(question_id=q2.id, text="VPC Endpoint")
        opt_igw = AnswerOptionModel(question_id=q2.id, text="Internet Gateway")
        opt_nat = AnswerOptionModel(question_id=q2.id, text="NAT Gateway")
        db.add_all([opt_endpoint, opt_igw, opt_nat])
        db.flush()
        q2.correct_option_id = opt_endpoint.id

        db.commit()
        print("Dados de exemplo criados com sucesso.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
