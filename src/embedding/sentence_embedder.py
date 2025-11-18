"""
KoSentenceBERT를 사용한 문장 임베딩
"""
from typing import List, Union
import numpy as np
from sentence_transformers import SentenceTransformer
import torch


class SentenceEmbedder:
    """문장 임베딩 생성기"""
    
    def __init__(
        self, 
        model_name: str = "jhgan/ko-sbert-nli",
        device: str = None
    ):
        """
        Args:
            model_name: 사용할 모델명
            device: 'cuda', 'cpu' 또는 None (자동 감지)
        """
        if device is None:
            device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        self.device = device
        self.model_name = model_name
        
        print(f"모델 로딩 중: {model_name}")
        print(f"디바이스: {device}")
        
        self.model = SentenceTransformer(model_name, device=device)
        
        # 임베딩 차원 확인
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        print(f"임베딩 차원: {self.embedding_dim}")
    
    def encode(
        self, 
        sentences: Union[str, List[str]], 
        batch_size: int = 32,
        show_progress: bool = False,
        convert_to_numpy: bool = True,
        normalize: bool = False
    ) -> Union[np.ndarray, torch.Tensor]:
        """
        문장을 벡터로 임베딩
        
        Args:
            sentences: 문장 또는 문장 리스트
            batch_size: 배치 크기
            show_progress: 진행률 표시 여부
            convert_to_numpy: numpy 배열로 변환 여부
            normalize: L2 정규화 여부
            
        Returns:
            임베딩 벡터
        """
        # 단일 문장인 경우 리스트로 변환
        if isinstance(sentences, str):
            sentences = [sentences]
        
        embeddings = self.model.encode(
            sentences,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            convert_to_numpy=convert_to_numpy,
            normalize_embeddings=normalize
        )
        
        return embeddings
    
    def encode_documents(
        self,
        documents: List[dict],
        text_field: str = 'text',
        batch_size: int = 32
    ) -> List[dict]:
        """
        문서 리스트를 임베딩하고 벡터를 문서에 추가
        
        Args:
            documents: 문서 리스트 (dict)
            text_field: 텍스트가 저장된 필드명
            batch_size: 배치 크기
            
        Returns:
            임베딩이 추가된 문서 리스트
        """
        texts = [doc.get(text_field, '') for doc in documents]
        
        print(f"문서 {len(texts)}개 임베딩 중...")
        embeddings = self.encode(
            texts, 
            batch_size=batch_size,
            show_progress=True,
            convert_to_numpy=True
        )
        
        # 문서에 임베딩 추가
        for doc, emb in zip(documents, embeddings):
            doc['embedding'] = emb.tolist()
            doc['embedding_model'] = self.model_name
        
        return documents
    
    def similarity(
        self, 
        embedding1: Union[np.ndarray, List], 
        embedding2: Union[np.ndarray, List]
    ) -> float:
        """
        두 임베딩 간의 코사인 유사도 계산
        
        Args:
            embedding1: 첫 번째 임베딩
            embedding2: 두 번째 임베딩
            
        Returns:
            코사인 유사도 (-1 ~ 1)
        """
        if isinstance(embedding1, list):
            embedding1 = np.array(embedding1)
        if isinstance(embedding2, list):
            embedding2 = np.array(embedding2)
        
        # 코사인 유사도
        similarity = np.dot(embedding1, embedding2) / (
            np.linalg.norm(embedding1) * np.linalg.norm(embedding2)
        )
        
        return float(similarity)
    
    def get_embedding_dim(self) -> int:
        """임베딩 차원 반환"""
        return self.embedding_dim


if __name__ == "__main__":
    # 테스트 코드
    embedder = SentenceEmbedder()
    
    # 단일 문장 임베딩
    sentence = "스마트시티 데이터 기반 수질 분석 기술"
    embedding = embedder.encode(sentence)
    print(f"문장: {sentence}")
    print(f"임베딩 shape: {embedding.shape}")
    print(f"임베딩 값 (처음 5개): {embedding[0][:5]}")
    
    # 여러 문장 임베딩
    sentences = [
        "인공지능 기반 농업 관리 시스템",
        "IoT를 활용한 스마트팜 기술",
        "블록체인 기반 데이터 보안"
    ]
    
    embeddings = embedder.encode(sentences)
    print(f"\n문장 {len(sentences)}개 임베딩 완료")
    print(f"임베딩 shape: {embeddings.shape}")
    
    # 유사도 계산
    sim = embedder.similarity(embeddings[0], embeddings[1])
    print(f"\n유사도 (문장1 vs 문장2): {sim:.4f}")
